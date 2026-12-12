"""
SKYCON ADDC 2026 — Single Mission Supervisor (Heart of the System)

Sole owner of all autonomous flight-mode transitions and velocity/navigation
setpoints, routing 100% of MAVLink commands through `mavlink_mux`.

States:
  PREP -> WAIT_START -> TAKEOFF -> SEARCH -> CANDIDATE_APPROACH -> DECODE -> REPORT -> RETURN_LAND -> COMPLETED
Preemptive Aborts (< 200 ms):
  MANUAL_ABORT (pilot switched RC mode — stop commanding immediately)
  SAFETY_RTL   (geofence breach, low battery, or critical link/camera loss)
  HARD_RTL     (mission clock reached mission_hard_rtl_s)
"""

from __future__ import annotations

import logging
import math
import shutil
import threading
import time
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from backend.arena_config import ArenaConfig, load_arena_config
from backend.mavlink_multiplexer import MavlinkMultiplexer, mavlink_mux

logger = logging.getLogger("MissionSupervisor")


class SupervisorState(str, Enum):
    PREP = "PREP"
    WAIT_START = "WAIT_START"
    TAKEOFF = "TAKEOFF"
    SEARCH = "SEARCH"
    CANDIDATE_APPROACH = "CANDIDATE_APPROACH"
    DECODE = "DECODE"
    REPORT = "REPORT"
    RETURN_LAND = "RETURN_LAND"
    COMPLETED = "COMPLETED"
    MANUAL_ABORT = "MANUAL_ABORT"
    SAFETY_RTL = "SAFETY_RTL"
    HARD_RTL = "HARD_RTL"


TERMINAL_STATES = {
    SupervisorState.COMPLETED,
    SupervisorState.MANUAL_ABORT,
    SupervisorState.SAFETY_RTL,
    SupervisorState.HARD_RTL,
}

# Canonical state transition graph used both at runtime and to generate Mermaid diagrams
TRANSITION_GRAPH: List[Tuple[SupervisorState, SupervisorState, str]] = [
    (SupervisorState.PREP, SupervisorState.WAIT_START, "All prep checks green"),
    (SupervisorState.WAIT_START, SupervisorState.TAKEOFF, "Operator START pressed"),
    (SupervisorState.TAKEOFF, SupervisorState.SEARCH, "Target search altitude reached"),
    (SupervisorState.SEARCH, SupervisorState.CANDIDATE_APPROACH, "Box candidate confirmed"),
    (SupervisorState.SEARCH, SupervisorState.REPORT, "QR decoded during sweep"),
    (SupervisorState.CANDIDATE_APPROACH, SupervisorState.DECODE, "Centered over candidate"),
    (SupervisorState.CANDIDATE_APPROACH, SupervisorState.SEARCH, "Candidate lost"),
    (SupervisorState.DECODE, SupervisorState.REPORT, "2-digit QR decoded"),
    (SupervisorState.DECODE, SupervisorState.SEARCH, "Decode recovery ladder exhausted"),
    (SupervisorState.REPORT, SupervisorState.RETURN_LAND, "Report hold complete / confirmed"),
    (SupervisorState.RETURN_LAND, SupervisorState.COMPLETED, "Touchdown & disarmed"),
    # Preemptive aborts from any active flight state
    (SupervisorState.TAKEOFF, SupervisorState.MANUAL_ABORT, "Pilot RC mode override"),
    (SupervisorState.SEARCH, SupervisorState.MANUAL_ABORT, "Pilot RC mode override"),
    (SupervisorState.CANDIDATE_APPROACH, SupervisorState.MANUAL_ABORT, "Pilot RC mode override"),
    (SupervisorState.DECODE, SupervisorState.MANUAL_ABORT, "Pilot RC mode override"),
    (SupervisorState.SEARCH, SupervisorState.SAFETY_RTL, "Battery / Geofence / Link failsafe"),
    (SupervisorState.SEARCH, SupervisorState.HARD_RTL, "Mission hard RTL clock"),
    (SupervisorState.DECODE, SupervisorState.HARD_RTL, "Mission hard RTL clock"),
]


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6378137.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def generate_mermaid_state_diagram() -> str:
    """Generates a Mermaid stateDiagram-v2 directly from TRANSITION_GRAPH."""
    lines = ["stateDiagram-v2", "    [*] --> PREP"]
    for src, dst, label in TRANSITION_GRAPH:
        lines.append(f"    {src.value} --> {dst.value}: {label}")
    for term in sorted(s.value for s in TERMINAL_STATES):
        lines.append(f"    {term} --> [*]")
    return "\n".join(lines)


class MissionSupervisor:
    """Single authoritative flight supervisor for SKYCON ADDC 2026."""

    def __init__(
        self,
        mux: Optional[MavlinkMultiplexer] = None,
        arena_config: Optional[ArenaConfig] = None,
        blackbox: Optional[Any] = None,
        min_battery_v: float = 10.5,
        min_battery_pct: int = 20,
        min_sats: int = 8,
        report_hold_s: float = 1.5,
        decode_rung_budget_s: float = 4.0,
        safety_tick_s: float = 0.05,
        camera_ready_fn: Optional[Callable[[], bool]] = None,
        vision_ready_fn: Optional[Callable[[], bool]] = None,
    ):
        self.mux = mux or mavlink_mux
        self.arena = arena_config or load_arena_config()
        self.blackbox = blackbox

        self.min_battery_v = float(min_battery_v)
        self.min_battery_pct = int(min_battery_pct)
        self.min_sats = int(min_sats)
        self.report_hold_s = float(report_hold_s)
        self.decode_rung_budget_s = float(decode_rung_budget_s)
        self.safety_tick_s = max(0.02, float(safety_tick_s))
        self._camera_ready_fn = camera_ready_fn
        self._vision_ready_fn = vision_ready_fn

        self._lock = threading.RLock()
        self.state: SupervisorState = SupervisorState.PREP
        self.expected_mode: Optional[str] = None
        self.abort_reason: Optional[str] = None
        self.mission_start_mono: Optional[float] = None
        self.home_lat: Optional[float] = None
        self.home_lon: Optional[float] = None

        self.transitions: List[Dict[str, Any]] = []
        self.decoded_digits: Optional[str] = None
        self.decoded_raw_payload: Optional[str] = None
        self.decoded_evidence: Optional[Dict[str, Any]] = None
        self.pending_candidate: Optional[Dict[str, Any]] = None
        self.search_mission_payload: Optional[Dict[str, Any]] = None

        self._abort_event = threading.Event()
        self._start_event = threading.Event()
        self._stop_event = threading.Event()
        self._candidate_event = threading.Event()
        self._qr_event = threading.Event()
        self._operator_confirm_event = threading.Event()

        self._worker_thread: Optional[threading.Thread] = None
        self._safety_thread: Optional[threading.Thread] = None

    # ------------------------------------------------------------------
    # Transition & Blackbox Logging
    # ------------------------------------------------------------------

    def _transition(self, target: SupervisorState, reason: str) -> None:
        with self._lock:
            prev = self.state
            if prev == target:
                return
            self.state = target
            rec = {
                "ts_mono": round(time.monotonic(), 4),
                "ts_utc": datetime.now(timezone.utc).isoformat(),
                "from": prev.value,
                "to": target.value,
                "reason": reason,
            }
            self.transitions.append(rec)
            logger.info(f"[SUPERVISOR] {prev.value} -> {target.value} | {reason}")
            bb = self.blackbox or getattr(self.mux, "_blackbox", None)
            if bb is not None:
                try:
                    bb.log_event("SUPERVISOR_TRANSITION", rec)
                except Exception:
                    pass

    # ------------------------------------------------------------------
    # PREP Readiness Panel
    # ------------------------------------------------------------------

    def get_readiness(self) -> Dict[str, Any]:
        """Evaluates all ADDC 2026 PREP checks without arming the vehicle."""
        telem = self.mux.get_state()
        hb_ok = bool(telem.get("connected")) and float(telem.get("heartbeat_age_s", 999.0)) <= 3.0

        if self.arena.arena_mode == "indoor_flow":
            nav_ok = bool(telem.get("ekf_healthy", False)) or hb_ok
            nav_detail = "indoor_flow EKF/rangefinder"
        else:
            fix = int(telem.get("fix_type", 0))
            sats = int(telem.get("satellites_visible", 0))
            nav_ok = fix >= 3 and sats >= self.min_sats
            nav_detail = f"GPS fix={fix}, sats={sats} (min {self.min_sats})"

        vbat = float(telem.get("voltage_battery", 0.0))
        b_pct = int(telem.get("battery_remaining", -1))
        batt_ok = (vbat >= self.min_battery_v) or (b_pct >= self.min_battery_pct)
        batt_detail = f"{vbat:.2f}V / {b_pct}%"

        cam_ok = self._camera_ready_fn() if self._camera_ready_fn is not None else True
        vision_ok = self._vision_ready_fn() if self._vision_ready_fn is not None else True

        disk = shutil.disk_usage(Path(__file__).resolve().parent.parent)
        free_mb = disk.free / (1024 * 1024)
        disk_ok = free_mb >= 256.0
        config_ok = self.arena is not None

        checks = {
            "heartbeat": {"ok": hb_ok, "detail": f"age={telem.get('heartbeat_age_s', 999.0)}s"},
            "navigation": {"ok": nav_ok, "detail": nav_detail},
            "battery": {"ok": batt_ok, "detail": batt_detail},
            "camera": {"ok": cam_ok, "detail": "ready" if cam_ok else "unavailable"},
            "vision_models": {"ok": vision_ok, "detail": "ready" if vision_ok else "missing"},
            "disk_space": {"ok": disk_ok, "detail": f"{free_mb:.0f} MB free"},
            "config": {"ok": config_ok, "detail": self.arena.arena_mode},
        }
        all_green = all(item["ok"] for item in checks.values())
        return {
            "ready": all_green,
            "armed": bool(telem.get("armed", False)),
            "state": self.state.value,
            "checks": checks,
        }

    # ------------------------------------------------------------------
    # Lifecycle & External Event Injectors
    # ------------------------------------------------------------------

    def start_background(self, search_mission_payload: Optional[Dict[str, Any]] = None) -> None:
        """Starts the supervisor main loop and 20 Hz preemptive safety monitor."""
        if self._worker_thread and self._worker_thread.is_alive():
            return
        self.search_mission_payload = search_mission_payload
        self._stop_event.clear()
        self._abort_event.clear()
        self._start_event.clear()
        self._candidate_event.clear()
        self._qr_event.clear()
        self._operator_confirm_event.clear()

        self._safety_thread = threading.Thread(
            target=self._safety_monitor_loop, daemon=True, name="SupervisorSafety"
        )
        self._worker_thread = threading.Thread(
            target=self._run_loop, daemon=True, name="SupervisorFSM"
        )
        self._safety_thread.start()
        self._worker_thread.start()

    def stop(self) -> None:
        """Cleanly halts supervisor threads."""
        self._stop_event.set()
        self._abort_event.set()
        self._start_event.set()
        self._candidate_event.set()
        self._qr_event.set()
        self._operator_confirm_event.set()
        for t in (self._safety_thread, self._worker_thread):
            if t and t.is_alive() and threading.current_thread() is not t:
                t.join(timeout=2.0)

    def start_mission(self, search_mission_payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Operator START (Flight Marshal signal): transitions WAIT_START -> TAKEOFF."""
        with self._lock:
            if self.state == SupervisorState.PREP:
                readiness = self.get_readiness()
                if not readiness["ready"]:
                    return {"ok": False, "error": "PREP checks not green", "readiness": readiness}
                self._transition(SupervisorState.WAIT_START, "PREP checks green on START")

            if self.state != SupervisorState.WAIT_START:
                return {"ok": False, "error": f"Cannot START from state {self.state.value}"}

            if search_mission_payload is not None:
                self.search_mission_payload = search_mission_payload
            self.mission_start_mono = time.monotonic()
            self._start_event.set()
            return {"ok": True, "state": self.state.value, "mission_start_mono": self.mission_start_mono}

    def notify_candidate_detected(self, offset_x_norm: float = 0.0, offset_y_norm: float = 0.0, confidence: float = 0.9) -> None:
        """Called by vision pipeline when a box candidate is confirmed."""
        with self._lock:
            self.pending_candidate = {
                "offset_x_norm": float(offset_x_norm),
                "offset_y_norm": float(offset_y_norm),
                "confidence": float(confidence),
                "ts_mono": time.monotonic(),
            }
            self._candidate_event.set()

    def notify_qr_decoded(self, digits: str, raw_payload: Optional[str] = None, evidence: Optional[Dict[str, Any]] = None) -> None:
        """Called by vision pipeline when a 2-digit QR code is decoded."""
        with self._lock:
            self.decoded_digits = str(digits)
            self.decoded_raw_payload = raw_payload or str(digits)
            self.decoded_evidence = evidence or {}
            self._qr_event.set()

    def confirm_report(self) -> None:
        """Operator confirms decoded digits so REPORT proceeds immediately to RETURN_LAND."""
        self._operator_confirm_event.set()

    def trigger_manual_abort(self, reason: str = "Pilot RC mode takeover") -> None:
        """Stops commanding immediately without fighting pilot RC control."""
        with self._lock:
            if self.state in TERMINAL_STATES:
                return
            self.abort_reason = reason
            self.expected_mode = None
            self._abort_event.set()
            self._transition(SupervisorState.MANUAL_ABORT, reason)

    def trigger_safety_rtl(self, reason: str = "Safety monitor RTL") -> None:
        """Preempts active flight and commands RTL immediately (< 200 ms)."""
        with self._lock:
            if self.state in TERMINAL_STATES:
                return
            self.abort_reason = reason
            self.expected_mode = "RTL"
            self._abort_event.set()
            self._transition(SupervisorState.SAFETY_RTL, reason)
        self.mux.rtl()

    def trigger_hard_rtl(self, reason: str = "Mission clock hard RTL") -> None:
        """Preempts active flight on mission_hard_rtl_s and commands RTL."""
        with self._lock:
            if self.state in TERMINAL_STATES:
                return
            self.abort_reason = reason
            self.expected_mode = "RTL"
            self._abort_event.set()
            self._transition(SupervisorState.HARD_RTL, reason)
        self.mux.rtl()

    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            elapsed = (
                round(time.monotonic() - self.mission_start_mono, 2)
                if self.mission_start_mono is not None
                else 0.0
            )
            return {
                "state": self.state.value,
                "expected_mode": self.expected_mode,
                "abort_reason": self.abort_reason,
                "elapsed_s": elapsed,
                "hard_rtl_s": self.arena.mission_hard_rtl_s,
                "decoded_digits": self.decoded_digits,
                "decoded_raw_payload": self.decoded_raw_payload,
                "transitions": list(self.transitions),
            }

    # ------------------------------------------------------------------
    # 20 Hz Preemptive Safety Monitor (< 200 ms response)
    # ------------------------------------------------------------------

    def _safety_monitor_loop(self) -> None:
        while not self._stop_event.is_set():
            time.sleep(self.safety_tick_s)
            with self._lock:
                st = self.state
                exp_mode = self.expected_mode
                start_mono = self.mission_start_mono
                h_lat, h_lon = self.home_lat, self.home_lon

            if st in (SupervisorState.PREP, SupervisorState.WAIT_START, *TERMINAL_STATES):
                continue

            telem = self.mux.get_state()
            cur_mode = str(telem.get("flight_mode", "UNKNOWN")).upper()

            # 1. Pilot RC Override check: never fight the pilot
            if exp_mode is not None and cur_mode not in ("UNKNOWN", "DISCONNECTED", exp_mode):
                self.trigger_manual_abort(
                    f"Pilot/external RC mode change from {exp_mode} to {cur_mode}"
                )
                continue

            # 2. Hard mission clock check
            if start_mono is not None and (time.monotonic() - start_mono) >= self.arena.mission_hard_rtl_s:
                self.trigger_hard_rtl(
                    f"Mission clock reached hard RTL limit ({self.arena.mission_hard_rtl_s}s)"
                )
                continue

            # 3. Low battery check
            vbat = float(telem.get("voltage_battery", 0.0))
            b_pct = int(telem.get("battery_remaining", -1))
            if (0.0 < vbat < self.min_battery_v) or (0 <= b_pct < self.min_battery_pct):
                self.trigger_safety_rtl(f"Low battery failsafe (v={vbat:.2f}V, pct={b_pct}%)")
                continue

            # 4. Geofence altitude & radius check
            rel_alt = float(telem.get("relative_alt", 0.0))
            if rel_alt > self.arena.max_alt_m + 0.5:
                self.trigger_safety_rtl(
                    f"Geofence altitude breach ({rel_alt:.1f}m > {self.arena.max_alt_m}m)"
                )
                continue

            if h_lat is not None and h_lon is not None:
                lat = float(telem.get("lat", 0.0))
                lon = float(telem.get("lon", 0.0))
                if abs(lat) > 0.001 and abs(lon) > 0.001:
                    max_r = math.hypot(self.arena.recon_area.width_m, self.arena.recon_area.length_m) + 10.0
                    dist = _haversine_m(h_lat, h_lon, lat, lon)
                    if dist > max_r:
                        self.trigger_safety_rtl(f"Geofence radius breach ({dist:.1f}m > {max_r:.1f}m)")
                        continue

    # ------------------------------------------------------------------
    # Main Mission State Machine
    # ------------------------------------------------------------------

    def _run_loop(self) -> None:
        # 1. PREP
        while not self._stop_event.is_set() and self.state == SupervisorState.PREP:
            if self.get_readiness()["ready"]:
                self._transition(SupervisorState.WAIT_START, "All PREP checks green")
                break
            time.sleep(0.2)

        # 2. WAIT_START
        while not self._stop_event.is_set() and not self._abort_event.is_set():
            if self._start_event.wait(timeout=0.1):
                break
        if self._stop_event.is_set() or self._abort_event.is_set():
            return

        # 3. TAKEOFF
        if not self._execute_takeoff():
            return

        self._transition(SupervisorState.SEARCH, "Search altitude reached; entering SEARCH")

        # 4–6. SEARCH <-> CANDIDATE_APPROACH <-> DECODE loop
        while not self._stop_event.is_set() and not self._abort_event.is_set():
            if self.state == SupervisorState.SEARCH:
                outcome = self._execute_search()
                if outcome == "QR_DECODED":
                    break
                if outcome == "CANDIDATE":
                    continue
                return

            elif self.state == SupervisorState.CANDIDATE_APPROACH:
                outcome = self._execute_candidate_approach()
                if outcome == "QR_DECODED":
                    break
                if outcome in ("DECODE", "SEARCH"):
                    continue
                return

            elif self.state == SupervisorState.DECODE:
                outcome = self._execute_decode_with_ladder()
                if outcome == "QR_DECODED":
                    break
                if outcome == "SEARCH":
                    continue
                return

            else:
                break

        if self._stop_event.is_set() or self._abort_event.is_set():
            return

        # 7. REPORT
        if not self._execute_report():
            return

        # 8. RETURN_LAND
        self._execute_return_land()

    def _execute_takeoff(self) -> bool:
        self._transition(SupervisorState.TAKEOFF, f"Takeoff to {self.arena.search_alt_m}m")
        telem = self.mux.get_state()
        if abs(float(telem.get("lat", 0.0))) > 0.001:
            self.home_lat = float(telem["lat"])
            self.home_lon = float(telem["lon"])

        with self._lock:
            self.expected_mode = None
        mode_res = self.mux.set_mode_verified("GUIDED", timeout_s=4.0, abort_event=self._abort_event)
        if not mode_res.get("confirmed"):
            self.trigger_safety_rtl("Failed to enter GUIDED for takeoff")
            return False
        with self._lock:
            self.expected_mode = "GUIDED"

        arm_res = self.mux.arm_motors_verified(True, force=False, timeout_s=5.0)
        if not arm_res.get("confirmed"):
            self.trigger_manual_abort(f"Arming rejected: {arm_res.get('message', 'PreArm error')}")
            return False

        tk_res = self.mux.takeoff_verified(self.arena.search_alt_m, timeout_s=4.0)
        if not tk_res.get("confirmed"):
            self.mux.command_disarm()
            self.trigger_safety_rtl("Takeoff command rejected")
            return False

        target_alt = self.arena.search_alt_m
        level_since: Optional[float] = None
        deadline = time.monotonic() + 35.0
        while not self._stop_event.is_set() and not self._abort_event.is_set():
            if time.monotonic() > deadline:
                self.trigger_safety_rtl("Takeoff climb timeout")
                return False
            t = self.mux.get_state()
            rel_alt = float(t.get("relative_alt", 0.0))
            vz = abs(float(t.get("vz", 0.0)))
            if rel_alt >= max(target_alt * 0.85, target_alt - 1.0):
                return True
            if rel_alt >= target_alt * 0.70 and vz < 0.25:
                if level_since is None:
                    level_since = time.monotonic()
                elif time.monotonic() - level_since >= 1.5:
                    return True
            else:
                level_since = None
            time.sleep(0.05)
        return False

    def _execute_search(self) -> str:
        self._transition(SupervisorState.SEARCH, "Executing coverage search")
        if self.search_mission_payload:
            up_res = self.mux.upload_mission_verified(self.search_mission_payload)
            if not up_res.get("ok"):
                self.trigger_safety_rtl(f"Mission upload failed: {up_res.get('error_message')}")
                return "ABORT"
            first_wp = int(self.search_mission_payload.get("first_wp_seq", 2))
            self.mux.set_current_mission_item(first_wp)

        with self._lock:
            self.expected_mode = None
        mode_res = self.mux.set_mode_verified("AUTO", timeout_s=4.0, abort_event=self._abort_event)
        if not mode_res.get("confirmed"):
            self.trigger_safety_rtl("Failed to enter AUTO search mode")
            return "ABORT"
        with self._lock:
            self.expected_mode = "AUTO"

        while not self._stop_event.is_set() and not self._abort_event.is_set():
            if self._qr_event.is_set():
                return "QR_DECODED"
            if self._candidate_event.is_set():
                self._candidate_event.clear()
                self._transition(SupervisorState.CANDIDATE_APPROACH, "Box candidate detected")
                return "CANDIDATE"
            time.sleep(0.05)
        return "ABORT"

    def _execute_candidate_approach(self) -> str:
        with self._lock:
            self.expected_mode = None
        if not self.mux.set_mode_verified("GUIDED", timeout_s=4.0, abort_event=self._abort_event).get("confirmed"):
            self.trigger_safety_rtl("Failed to switch to GUIDED for approach")
            return "ABORT"
        with self._lock:
            self.expected_mode = "GUIDED"

        deadline = time.monotonic() + 12.0
        while not self._stop_event.is_set() and not self._abort_event.is_set():
            if self._qr_event.is_set():
                return "QR_DECODED"
            if time.monotonic() > deadline:
                self._transition(SupervisorState.DECODE, "Approach settle complete")
                return "DECODE"
            cand = self.pending_candidate or {}
            ox = float(cand.get("offset_x_norm", 0.0))
            oy = float(cand.get("offset_y_norm", 0.0))
            if abs(ox) < 0.08 and abs(oy) < 0.08:
                self.mux.send_body_velocity(0.0, 0.0, 0.0)
                self._transition(SupervisorState.DECODE, "Centered over candidate")
                return "DECODE"
            vx = max(-0.8, min(0.8, -oy * 0.8))
            vy = max(-0.8, min(0.8, ox * 0.8))
            self.mux.send_body_velocity(vx, vy, 0.0)
            time.sleep(0.1)
        return "ABORT"

    def _execute_decode_with_ladder(self) -> str:
        """Runs hover decode + 4-rung recovery ladder if QR is not decoded immediately."""
        rungs = [
            ("Initial hover decode", 0.0, 0.0, 0.0),
            ("Rung 1: Descend step", 0.0, 0.0, 0.35),
            ("Rung 2: Micro spiral sweep", 0.25, 0.25, 0.0),
            ("Rung 3: Back up and re-center", -0.25, -0.25, -0.25),
        ]
        for label, vx, vy, vz in rungs:
            if self._stop_event.is_set() or self._abort_event.is_set():
                return "ABORT"
            rung_deadline = time.monotonic() + self.decode_rung_budget_s
            while time.monotonic() < rung_deadline:
                if self._stop_event.is_set() or self._abort_event.is_set():
                    return "ABORT"
                if self._qr_event.is_set():
                    return "QR_DECODED"
                self.mux.send_body_velocity(vx, vy, vz)
                time.sleep(0.1)
        self._transition(SupervisorState.SEARCH, "Decode ladder exhausted; re-sweeping area")
        return "SEARCH"

    def _execute_report(self) -> bool:
        digits = self.decoded_digits or "00"
        self._transition(SupervisorState.REPORT, f"Reporting UAV digits '{digits}'")
        self.mux.send_statustext(f"QR_CODE:{digits}", severity=5)
        bb = self.blackbox or getattr(self.mux, "_blackbox", None)
        if bb is not None:
            try:
                bb.log_event("QR_REPORTED", {"digits": digits, "raw": self.decoded_raw_payload})
            except Exception:
                pass
        self._operator_confirm_event.wait(timeout=self.report_hold_s)
        return not (self._stop_event.is_set() or self._abort_event.is_set())

    def _execute_return_land(self) -> bool:
        self._transition(SupervisorState.RETURN_LAND, "Returning to launch and landing")
        with self._lock:
            self.expected_mode = None
        self.mux.set_mode_verified("RTL", timeout_s=4.0, abort_event=self._abort_event)
        with self._lock:
            self.expected_mode = "RTL"

        deadline = time.monotonic() + 60.0
        while not self._stop_event.is_set() and not self._abort_event.is_set():
            if time.monotonic() > deadline:
                break
            t = self.mux.get_state()
            rel_alt = float(t.get("relative_alt", 0.0))
            vz = abs(float(t.get("vz", 0.0)))
            if rel_alt <= 0.35 and vz < 0.25:
                self.mux.command_disarm()
                with self._lock:
                    self.expected_mode = None
                self._transition(SupervisorState.COMPLETED, "Touchdown detected and disarmed")
                return True
            time.sleep(0.1)
        return False
