"""
=====================================================================================
SKYCON MASTER ARCHITECTURE - 4G CELLULAR & CLOUD SYNCHRONIZATION
MODULE: cloud_sync.py
Resilient Non-Blocking Cloud Relay Client for PythonAnywhere Cloud GCS
=====================================================================================
Features:
  - 4 Hz Telemetry Push (`POST /api/sync/telemetry`) that NEVER blocks on mission uploads
    or autonomous takeoff climb loops.
  - Bounded Command Deduplication (last 500 `cmd_id`s).
  - Dual Execution Lanes:
      1. Preemptive Safety Lane (`RTL`, `LAND`, `DISARM`, `SET_MODE`): sets abort event
         immediately and runs on a fast daemon thread -> `/api/sync/command-result`.
      2. Dedicated Background Mission Worker (`UPLOAD_MISSION`, `EXECUTE_MISSION`,
         `CLEAR_MISSION`): runs asynchronously -> `/api/sync/mission-status` and
         `/api/sync/command-result`.
  - Resilient Callback Retry Buffer (up to 30s retry window) across 4G dropouts.
  - Strict Air-Gap Isolation: no direct flight control methods exposed on service.
=====================================================================================
"""

from __future__ import annotations

import collections
import json
import logging
import os
import queue
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from backend.mavlink_multiplexer import mavlink_mux
from backend.mission_engine import mission_engine
from backend.settings import settings  # noqa: F401
from backend.simple_json_store import compute_sha256, json_store

logger = logging.getLogger("CloudSyncService")

PREEMPTIVE_SAFETY_COMMANDS = frozenset({"RTL", "RETURN", "LAND", "DISARM", "SET_MODE", "EMERGENCY_RTL", "BRAKE"})
MISSION_WORKER_COMMANDS = frozenset({"UPLOAD_MISSION", "EXECUTE_MISSION", "CLEAR_MISSION"})
CALLBACK_RETRY_TTL_SECONDS = 30.0


class CloudSyncService:
    """
    Manages outbound REST synchronization and decoupled command execution between
    Raspberry Pi 4 companion computer and PythonAnywhere cloud hosting.
    """

    def __init__(
        self,
        cloud_url: Optional[str] = None,
        api_key: Optional[str] = None,
        sync_interval_s: float = 0.25,
        max_spool_records: int = 500,
    ):
        raw_cloud = (
            cloud_url.rstrip("/")
            if cloud_url is not None
            else os.environ.get("SKYCON_CLOUD_URL", "https://teamskycon.pythonanywhere.com").rstrip("/")
        )
        is_cloud_server = bool(
            os.environ.get("PYTHONANYWHERE_DOMAIN") or os.environ.get("PYTHONANYWHERE_SITE")
        )
        self.cloud_url = "" if is_cloud_server else raw_cloud
        self.api_key = api_key or os.environ.get("SKYCON_CLOUD_API_KEY", "saeindia_cloud_key_2026")
        self.sync_interval_s = float(sync_interval_s)
        self.max_spool_records = int(max_spool_records)

        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._mission_worker_thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()

        # Link status
        self.is_online = False
        self.consecutive_failures = 0
        self.last_sync_time = 0.0
        self.last_latency_ms = 0.0
        self.backoff_delay_s = 1.0
        self.total_packets_synced = 0
        self.total_packets_spooled = 0

        # Duplicate suppression & bounded cmd_id deduplication (last 500 IDs)
        self._synced_event_hashes: set = set()
        self._executed_cmd_ids: collections.deque = collections.deque(maxlen=500)
        self._executed_cmd_set: set = set()

        # Dual execution lane coordination
        self._mission_abort_event = threading.Event()
        self._mission_worker_queue: queue.Queue = queue.Queue(maxsize=32)
        self._last_safety_preempt_ts = 0.0

        # Callback retry buffers (for /api/sync/mission-status & /api/sync/command-result)
        self._upload_results_buffer: List[Dict[str, Any]] = []
        self._callback_retry_buffer: List[Dict[str, Any]] = []

    def start(self) -> None:
        """Starts 4 Hz cloud sync loop and dedicated background mission worker thread."""
        with self._lock:
            if self._running:
                return
            if not self.cloud_url and not (
                os.environ.get("PYTHONANYWHERE_DOMAIN") or os.environ.get("PYTHONANYWHERE_SITE")
            ):
                self.cloud_url = os.environ.get(
                    "SKYCON_CLOUD_URL", "https://teamskycon.pythonanywhere.com"
                ).rstrip("/")
            self._running = True
            self._thread = threading.Thread(
                target=self._sync_loop, daemon=True, name="SkyconCloudSync"
            )
            self._mission_worker_thread = threading.Thread(
                target=self._mission_worker_loop, daemon=True, name="SkyconMissionWorker"
            )
            self._mission_worker_thread.start()
            self._thread.start()
            logger.info(
                f"CloudSyncService dual-lane workers started (target: {self.cloud_url or 'Local-Only'})."
            )

    def stop(self) -> None:
        """Stops sync loop and background mission worker cleanly."""
        with self._lock:
            self._running = False
            self._mission_abort_event.set()
            try:
                self._mission_worker_queue.put_nowait(None)
            except queue.Full:
                pass
            sync_t = self._thread
            mission_t = self._mission_worker_thread
        if sync_t and sync_t.is_alive() and threading.current_thread() is not sync_t:
            sync_t.join(timeout=1.5)
        if mission_t and mission_t.is_alive() and threading.current_thread() is not mission_t:
            mission_t.join(timeout=1.5)
        logger.info("CloudSyncService workers stopped.")

    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            spooled = json_store.load("offline_sync_spool", fallback=[])
            return {
                "configured": bool(self.cloud_url),
                "cloud_url": self.cloud_url or "Not Configured (Local-Only Mode)",
                "is_online": self.is_online,
                "consecutive_failures": self.consecutive_failures,
                "last_sync_time": self.last_sync_time,
                "last_sync_age_s": (
                    round(time.time() - self.last_sync_time, 1)
                    if self.last_sync_time > 0
                    else 999.0
                ),
                "last_latency_ms": self.last_latency_ms,
                "backoff_delay_s": self.backoff_delay_s,
                "total_packets_synced": self.total_packets_synced,
                "spooled_records_count": len(spooled),
                "spooled_packets_count": len(spooled),
                "pending_callback_retries": len(self._callback_retry_buffer),
                "sync_interval_s": self.sync_interval_s,
            }

    # -------------------------------------------------------------------------
    # Core 4 Hz Synchronization Loop
    # -------------------------------------------------------------------------

    def _sync_loop(self) -> None:
        while self._running:
            try:
                if self.cloud_url:
                    self._perform_sync_cycle()
                time.sleep(self.sync_interval_s if self.is_online else self.backoff_delay_s)
            except Exception as e:
                logger.debug(f"Sync cycle exception: {e}")
                time.sleep(self.backoff_delay_s)

    def trigger_sync_now(self) -> Dict[str, Any]:
        if not self.cloud_url:
            return {"success": False, "error": "No cloud URL configured", "status": self.get_status()}
        res = self._perform_sync_cycle()
        return {"success": res, "status": self.get_status()}

    def _perform_sync_cycle(self) -> bool:
        if not self.cloud_url:
            return False
        snapshot = self._build_sync_payload()

        success, latency, resp_payload = self._dispatch_post(
            f"{self.cloud_url}/api/sync/telemetry", snapshot
        )

        with self._lock:
            if success:
                self.is_online = True
                self.consecutive_failures = 0
                self.backoff_delay_s = 1.0
                self.last_sync_time = time.time()
                self.last_latency_ms = round(latency, 1)
                self.total_packets_synced += 1

                if (
                    self._upload_results_buffer
                    and isinstance(snapshot, dict)
                    and snapshot.get("mission_upload_results")
                ):
                    delivered_ids = {
                        r.get("upload_id")
                        for r in snapshot.get("mission_upload_results", [])
                        if isinstance(r, dict)
                    }
                    self._upload_results_buffer = [
                        r
                        for r in self._upload_results_buffer
                        if r.get("upload_id") not in delivered_ids
                    ]

                commands = self._extract_pending_commands(resp_payload)
            else:
                self.is_online = False
                self.consecutive_failures += 1
                self.backoff_delay_s = min(30.0, self.backoff_delay_s * 2.0)
                self._spool_payload(snapshot)
                return False

        # Dispatch newly claimed commands immediately, then flush retry buffers & offline spool
        if commands:
            self._execute_cloud_commands(commands)

        self._flush_callback_retries()
        self._drain_spooled_records()

        return True

    @staticmethod
    def _extract_pending_commands(resp_payload: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not resp_payload or not isinstance(resp_payload, dict):
            return []
        raw_top = resp_payload.get("pending_commands")
        if isinstance(raw_top, list):
            return raw_top
        data_obj = resp_payload.get("data", {})
        if isinstance(data_obj, dict) and isinstance(data_obj.get("pending_commands"), list):
            return data_obj.get("pending_commands", [])
        return []

    # -------------------------------------------------------------------------
    # Command Deduplication & Dual-Lane Dispatch
    # -------------------------------------------------------------------------

    def _record_cmd_id(self, cmd_id: Optional[str]) -> bool:
        """Returns True if command is new; False if duplicate (already seen in last 500 IDs)."""
        if not cmd_id:
            return True
        with self._lock:
            if cmd_id in self._executed_cmd_set:
                return False
            if len(self._executed_cmd_ids) == self._executed_cmd_ids.maxlen:
                oldest = self._executed_cmd_ids.popleft()
                self._executed_cmd_set.discard(oldest)
            self._executed_cmd_ids.append(cmd_id)
            self._executed_cmd_set.add(cmd_id)
            return True

    def _execute_cloud_commands(self, commands: List[Dict[str, Any]]) -> None:
        """
        Routes incoming cloud commands onto either:
          - Preemptive Safety Lane (`RTL`, `LAND`, `DISARM`, `SET_MODE`) — aborts active
            climb loop immediately and runs on a dedicated fast daemon thread.
          - Background Mission Worker (`UPLOAD_MISSION`, `EXECUTE_MISSION`, `CLEAR_MISSION`) —
            keeps 4 Hz telemetry loop completely unblocked.
        """
        batch_ts = time.monotonic()

        # First scan: trigger immediate preemption BEFORE scheduling any mission items in the same batch
        for cmd in commands:
            cmd_type = str(cmd.get("cmd_type") or cmd.get("command") or "").upper()
            if cmd_type in PREEMPTIVE_SAFETY_COMMANDS:
                with self._lock:
                    self._last_safety_preempt_ts = batch_ts
                self._mission_abort_event.set()
                break

        for cmd in commands:
            cmd_id = cmd.get("cmd_id") or cmd.get("id")
            if not self._record_cmd_id(cmd_id):
                continue

            cmd_type = str(cmd.get("cmd_type") or cmd.get("command") or "").upper()
            payload = cmd.get("payload")
            if payload is None:
                payload = cmd.get("params") or {}
            logger.info(f"[CloudSync] Executing cloud command: {cmd_type} (id={cmd_id})")

            item = {
                "cmd_id": cmd_id,
                "cmd_type": cmd_type,
                "payload": payload,
                "received_at": batch_ts,
            }

            if cmd_type in PREEMPTIVE_SAFETY_COMMANDS:
                self._mission_abort_event.set()
                if self._running:
                    threading.Thread(
                        target=self._run_safety_command,
                        args=(item,),
                        daemon=True,
                        name=f"Safety-{cmd_type}",
                    ).start()
                else:
                    self._run_safety_command(item)
            elif cmd_type in MISSION_WORKER_COMMANDS:
                if self._running:
                    try:
                        self._mission_worker_queue.put_nowait(item)
                    except queue.Full:
                        logger.error(f"[CloudSync] Mission worker queue full, dropping {cmd_type} ({cmd_id})")
                        self._report_command_result(
                            cmd_id, False, None, "Mission worker queue full"
                        )
                else:
                    self._run_mission_command(item)
            else:
                # Other operator commands (ORBIT, REPOSITION, CHANGE_ALTITUDE, SET_YAW, etc.)
                if self._running:
                    threading.Thread(
                        target=self._run_misc_command,
                        args=(item,),
                        daemon=True,
                        name=f"Cmd-{cmd_type}",
                    ).start()
                else:
                    self._run_misc_command(item)

    def _mission_worker_loop(self) -> None:
        while self._running:
            try:
                item = self._mission_worker_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            if item is None:
                self._mission_worker_queue.task_done()
                break
            try:
                self._run_mission_command(item)
            except Exception as exc:
                logger.error(f"[CloudSync] Mission worker exception: {exc}")
            finally:
                self._mission_worker_queue.task_done()

    def _run_safety_command(self, item: Dict[str, Any]) -> None:
        cmd_id = item.get("cmd_id")
        cmd_type = item["cmd_type"]
        params = item.get("payload") or {}
        ok = False
        result_obj: Dict[str, Any] = {}
        err_msg: Optional[str] = None

        try:
            if cmd_type in ("RTL", "RETURN", "EMERGENCY_RTL"):
                res = mavlink_mux.command_rtl()
                ok = bool(res.get("ok") or res.get("confirmed"))
                result_obj = {"mode": "RTL", "detail": res}
                if not ok:
                    err_msg = res.get("message", "RTL failed")
            elif cmd_type == "LAND":
                res = mavlink_mux.command_land()
                ok = bool(res.get("ok") or res.get("confirmed"))
                result_obj = {"mode": "LAND", "detail": res}
                if not ok:
                    err_msg = res.get("message", "LAND failed")
            elif cmd_type == "DISARM":
                if params.get("force"):
                    res = mavlink_mux.arm_motors_verified(False, force=True)
                else:
                    res = mavlink_mux.command_disarm()
                ok = bool(res.get("ok") or res.get("confirmed"))
                result_obj = {"armed": False, "detail": res}
                if not ok:
                    err_msg = res.get("message", "DISARM failed")
            elif cmd_type == "SET_MODE":
                mode = str(params.get("mode", "LOITER")).upper()
                res = mavlink_mux.set_mode_verified(mode)
                ok = bool(res.get("ok") or res.get("confirmed"))
                result_obj = {"mode": mode, "detail": res}
                if not ok:
                    err_msg = res.get("message", f"SET_MODE({mode}) failed")
            elif cmd_type == "BRAKE":
                ok = bool(mavlink_mux.command_brake())
                result_obj = {"mode": "BRAKE"}
                if not ok:
                    err_msg = "BRAKE failed"
        except Exception as exc:
            ok = False
            err_msg = str(exc)

        self._report_command_result(cmd_id, ok, result_obj if ok else None, err_msg)

    def _run_mission_command(self, item: Dict[str, Any]) -> None:
        cmd_id = item.get("cmd_id")
        cmd_type = item["cmd_type"]
        params = item.get("payload") or {}

        try:
            if cmd_type == "UPLOAD_MISSION":
                upload_id = params.get("upload_id") or f"UPL_{int(time.time() * 1000)}"

                def _progress(status: str, count: int, err: Optional[str]) -> None:
                    if status == "UPLOADING" and self.cloud_url:
                        self._post_or_buffer(
                            f"{self.cloud_url}/api/sync/mission-status",
                            {
                                "upload_id": upload_id,
                                "cmd_id": cmd_id,
                                "status": "UPLOADING",
                                "verified_count": int(count),
                                "error_message": err,
                            },
                            buffer_on_failure=False,
                        )

                res = mavlink_mux.upload_mission_verified(params, progress_cb=_progress)
                if res.get("ok"):
                    mission_engine.waypoints = mavlink_mux.get_uploaded_waypoints()

                report = {
                    "upload_id": upload_id,
                    "cmd_id": cmd_id,
                    "status": res.get("status", "FAILED"),
                    "verified_count": int(res.get("verified_count", 0)),
                    "expected_count": int(res.get("expected_count", 0)),
                    "error_message": res.get("error_message"),
                    # Backward-compatible keys
                    "success": bool(res.get("ok")),
                    "waypointCount": int(res.get("verified_count", 0)),
                    "message": (
                        f"Mission uploaded & EEPROM verified ({res.get('verified_count', 0)} items)"
                        if res.get("ok")
                        else (res.get("error_message") or "Mission upload failed")
                    ),
                    "timestamp": time.time(),
                }
                delivered = False
                if self.cloud_url:
                    delivered = self._post_or_buffer(
                        f"{self.cloud_url}/api/sync/mission-status",
                        report,
                        buffer_on_failure=True,
                    )
                if not delivered:
                    with self._lock:
                        self._upload_results_buffer.append(report)
                        if len(self._upload_results_buffer) > 20:
                            self._upload_results_buffer = self._upload_results_buffer[-20:]

            elif cmd_type == "EXECUTE_MISSION":
                with self._lock:
                    if item.get("received_at", 0.0) <= self._last_safety_preempt_ts:
                        self._report_command_result(
                            cmd_id, False, None, "Aborted by safety command"
                        )
                        return
                    self._mission_abort_event.clear()

                res = mavlink_mux.execute_verified_mission(
                    params, abort_event=self._mission_abort_event
                )
                self._report_command_result(
                    cmd_id,
                    bool(res.get("ok")),
                    res.get("result"),
                    res.get("error_message"),
                )

            elif cmd_type == "CLEAR_MISSION":
                ok = bool(mavlink_mux.clear_mission())
                if ok:
                    mission_engine.waypoints = []
                self._report_command_result(
                    cmd_id,
                    ok,
                    {"cleared": True} if ok else None,
                    None if ok else "Failed to clear Pixhawk mission EEPROM",
                )
        except Exception as exc:
            logger.error(f"[CloudSync] Mission command {cmd_type} error: {exc}")
            self._report_command_result(cmd_id, False, None, str(exc))

    def _run_misc_command(self, item: Dict[str, Any]) -> None:
        cmd_id = item.get("cmd_id")
        cmd_type = item["cmd_type"]
        params = item.get("payload") or {}
        ok = False
        result_obj: Dict[str, Any] = {}
        err_msg: Optional[str] = None

        try:
            if cmd_type == "ARM":
                res = mavlink_mux.arm_motors_verified(True, force=bool(params.get("force", False)))
                ok = bool(res.get("ok") or res.get("confirmed"))
                result_obj = {"armed": True, "detail": res}
                if not ok:
                    err_msg = res.get("message")
            elif cmd_type == "TAKEOFF":
                res = mavlink_mux.takeoff_verified(float(params.get("altitude", 10.0)))
                ok = bool(res.get("ok") or res.get("confirmed"))
                result_obj = {"detail": res}
                if not ok:
                    err_msg = res.get("message")
            elif cmd_type == "ORBIT":
                ok = mavlink_mux.send_orbit(
                    radius_m=float(params.get("radius", 5.0)),
                    velocity_mps=float(params.get("speed", 2.0)),
                    lat=float(params.get("lat", 0.0)),
                    lon=float(params.get("lon", 0.0)),
                    alt_m=float(params.get("alt", 5.0)),
                )
                result_obj = {"orbit": ok}
            elif cmd_type == "REPOSITION":
                ok = mavlink_mux.reposition(
                    lat=float(params.get("lat", 0.0)),
                    lon=float(params.get("lon", 0.0)),
                    alt_m=float(params.get("alt", 5.0)),
                    speed_mps=float(params.get("speed", 2.0)),
                )
                result_obj = {"reposition": ok}
            elif cmd_type == "CHANGE_ALTITUDE":
                ok = mavlink_mux.change_altitude(float(params.get("altitude", 10.0)))
                result_obj = {"altitude": float(params.get("altitude", 10.0))}
            elif cmd_type == "SET_YAW":
                ok = mavlink_mux.set_yaw(
                    angle_deg=float(params.get("angle", 0.0)),
                    rate_dps=float(params.get("rate", 25.0)),
                    direction=int(params.get("direction", 1)),
                    is_relative=int(params.get("relative", 0)),
                )
                result_obj = {"yaw": float(params.get("angle", 0.0))}
            elif cmd_type == "SET_CURRENT_WP":
                ok = mavlink_mux.set_current_mission_item(int(params.get("seq", 1)))
                result_obj = {"seq": int(params.get("seq", 1))}
            elif cmd_type == "START_MISSION":
                ok = mavlink_mux.start_mission()
                result_obj = {"started": ok}
            else:
                err_msg = f"Unsupported cloud command '{cmd_type}'"
        except Exception as exc:
            ok = False
            err_msg = str(exc)

        self._report_command_result(cmd_id, ok, result_obj if ok else None, err_msg)

    # -------------------------------------------------------------------------
    # Callback Reporting & 30s Retry Buffer
    # -------------------------------------------------------------------------

    def _report_command_result(
        self,
        cmd_id: Optional[str],
        ok: bool,
        result: Optional[Dict[str, Any]],
        error_message: Optional[str],
    ) -> None:
        if not cmd_id or not self.cloud_url:
            return
        cb_payload = {
            "cmd_id": cmd_id,
            "status": "COMPLETED" if ok else "FAILED",
            "result": result,
            "error_message": error_message,
        }
        self._post_or_buffer(
            f"{self.cloud_url}/api/sync/command-result",
            cb_payload,
            buffer_on_failure=True,
        )

    def _post_or_buffer(
        self, url: str, payload: Dict[str, Any], buffer_on_failure: bool = True
    ) -> bool:
        ok, _, _ = self._dispatch_post(url, payload, timeout_s=4.0)
        if not ok and buffer_on_failure:
            with self._lock:
                self._callback_retry_buffer.append(
                    {"url": url, "payload": payload, "queued_at": time.time()}
                )
                if len(self._callback_retry_buffer) > 100:
                    self._callback_retry_buffer = self._callback_retry_buffer[-100:]
        return ok

    def _flush_callback_retries(self) -> None:
        now = time.time()
        with self._lock:
            if not self._callback_retry_buffer:
                return
            pending = [
                item
                for item in self._callback_retry_buffer
                if now - float(item["queued_at"]) <= CALLBACK_RETRY_TTL_SECONDS
            ]
            self._callback_retry_buffer = []

        still_pending = []
        for idx, entry in enumerate(pending):
            ok, _, _ = self._dispatch_post(entry["url"], entry["payload"], timeout_s=3.0)
            if not ok:
                still_pending.extend(pending[idx:])
                break

        if still_pending:
            with self._lock:
                combined = still_pending + self._callback_retry_buffer
                self._callback_retry_buffer = combined[-100:]

    def _build_sync_payload(self) -> Dict[str, Any]:
        telem = mavlink_mux.get_telemetry()
        status = mission_engine.get_status()

        payload = {
            "source": "SKYCON_COMPANION_PI4",
            "timestampUtc": datetime.now(timezone.utc).isoformat(),
            "telemetry": telem,
            "mission": status,
            "hash": compute_sha256({"t": telem.get("telemetry_age_s"), "m": status.get("state")}),
        }
        with self._lock:
            if self._upload_results_buffer:
                payload["mission_upload_results"] = list(self._upload_results_buffer)
        return payload

    def _spool_payload(self, payload: Dict[str, Any]) -> None:
        spool = json_store.load("offline_sync_spool", fallback=[])
        spool.append(payload)
        if len(spool) > self.max_spool_records:
            spool = spool[-self.max_spool_records :]
        json_store.save("offline_sync_spool", spool)
        self.total_packets_spooled += 1

    def _drain_spooled_records(self) -> None:
        spool = json_store.load("offline_sync_spool", fallback=[])
        if not spool:
            return

        logger.info(f"Draining {len(spool)} spooled offline records to cloud...")
        remaining = []
        drained_commands: List[Dict[str, Any]] = []
        for idx, record in enumerate(spool):
            rec_hash = record.get("hash")
            if rec_hash and rec_hash in self._synced_event_hashes:
                continue
            ok, _, drain_resp = self._dispatch_post(f"{self.cloud_url}/api/sync/telemetry", record)
            if ok:
                if rec_hash:
                    self._synced_event_hashes.add(rec_hash)
                self.total_packets_synced += 1
                drained_commands.extend(self._extract_pending_commands(drain_resp))
            else:
                remaining = spool[idx:]
                break

        json_store.save("offline_sync_spool", remaining)
        if drained_commands:
            self._execute_cloud_commands(drained_commands)

    def _dispatch_post(
        self, url: str, data: Dict[str, Any], timeout_s: float = 3.0
    ) -> Tuple[bool, float, Optional[Dict[str, Any]]]:
        t0 = time.time()
        try:
            req_data = json.dumps(data).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=req_data,
                headers={
                    "Content-Type": "application/json",
                    "X-Skycon-Auth": self.api_key,
                    "User-Agent": "SkyconCompanionPi4/2.0",
                },
                method="POST",
            )
            ctx = None
            if url.lower().startswith("https://"):
                try:
                    import ssl

                    ctx = ssl.create_default_context()
                except Exception:
                    ctx = None

            try:
                resp_ctx = (
                    urllib.request.urlopen(req, timeout=timeout_s, context=ctx)
                    if ctx is not None
                    else urllib.request.urlopen(req, timeout=timeout_s)
                )
            except Exception as ssl_err:
                if url.lower().startswith("https://"):
                    try:
                        import ssl

                        unverified_ctx = ssl._create_unverified_context()
                        resp_ctx = urllib.request.urlopen(
                            req, timeout=timeout_s, context=unverified_ctx
                        )
                    except Exception:
                        raise ssl_err
                else:
                    raise ssl_err

            with resp_ctx as resp:
                status_code = resp.getcode()
                latency_ms = (time.time() - t0) * 1000.0
                resp_payload = None
                try:
                    raw_bytes = resp.read()
                    if raw_bytes:
                        resp_payload = json.loads(raw_bytes.decode("utf-8"))
                except Exception:
                    pass
                return (200 <= status_code < 300), latency_ms, resp_payload
        except Exception as e:
            latency_ms = (time.time() - t0) * 1000.0
            logger.debug(f"CloudSync dispatch error to {url}: {e}")
            return False, latency_ms, None


# Global singleton instance
cloud_sync_service = CloudSyncService()
