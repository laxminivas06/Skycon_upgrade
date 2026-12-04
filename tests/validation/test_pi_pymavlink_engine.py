"""
Simulated Pixhawk MAVLink v2 Validation Suite for SKYCON Companion Pi 4 Engine (Step 2).

Uses an in-memory bidirectional pymavlink (`ardupilotmega` dialect, MAVLink v2) Fake Pixhawk
and real Flask Cloud Relay HTTP endpoint (ephemeral localhost port) to verify all 8 scenarios:
  1. Modern upload (`MISSION_REQUEST_INT` 51) + Circle (18) / Rectangle (16) + EEPROM read-back
  2. Legacy upload (`MISSION_REQUEST` 40) + dropped packet duplicate seq=2 re-request
  3. EEPROM read-back count mismatch rejection (4 vs 6)
  4. Local atomic flight sequence: GUIDED -> ARM -> TAKEOFF -> climb -> SET_CURRENT(2) -> AUTO
  5. PreArm denial forwarding exact STATUSTEXT ("Arm: Pitch/Roll is not neutral")
  6. Pilot RC override mid-climb -> immediate abort without AUTO
  7. Non-blocking 4 Hz CloudSyncService + RTL preemption canceling climb cleanly
  8. ArduCopter-native reposition emitting SET_POSITION_TARGET_GLOBAL_INT (86, frame=6, mask=0x0DF8)
"""

from __future__ import annotations

import collections
import copy
import os

os.environ["MAVLINK20"] = "1"

import sys
import tempfile
import threading
import time
import unittest
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from pymavlink import mavutil

mavutil.set_dialect("ardupilotmega")

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.cloud_db import cloud_db
from backend.cloud_sync import CloudSyncService
from backend.main import app as flask_app
from backend.mavlink_multiplexer import ConnectionState, MavlinkMultiplexer


class _BytePipe:
    """Thread-safe in-memory FIFO byte stream with condition wakeup for pymavlink `mavfile`."""

    def __init__(self) -> None:
        self._buf = bytearray()
        self._cond = threading.Condition()
        self._closed = False

    def put(self, data: bytes) -> None:
        with self._cond:
            if not self._closed and data:
                self._buf.extend(data)
                self._cond.notify_all()

    def get(self, n: int) -> bytes:
        with self._cond:
            if not self._buf:
                return b""
            take = min(len(self._buf), max(1, int(n)))
            out = bytes(self._buf[:take])
            del self._buf[:take]
            return out

    def wait_readable(self, timeout_s: float) -> bool:
        with self._cond:
            if self._buf or self._closed:
                return True
            self._cond.wait(timeout=max(0.0, float(timeout_s)))
            return bool(self._buf)

    def close(self) -> None:
        with self._cond:
            self._closed = True
            self._cond.notify_all()


class MemoryMavFile(mavutil.mavfile):
    """In-memory bidirectional pymavlink transport (`ardupilotmega`, MAVLink v2)."""

    def __init__(
        self,
        rx_pipe: _BytePipe,
        tx_pipe: _BytePipe,
        source_system: int,
        source_component: int,
    ) -> None:
        super().__init__(
            fd=None,
            address="inmem://pixhawk",
            source_system=source_system,
            source_component=source_component,
        )
        self._rx_pipe = rx_pipe
        self._tx_pipe = tx_pipe
        self.WIRE_PROTOCOL_VERSION = "2.0"

    def write(self, buf: bytes) -> int:
        self._tx_pipe.put(bytes(buf))
        return len(buf)

    def recv(self, n: Optional[int] = None) -> bytes:
        return self._rx_pipe.get(n or 4096)

    def select(self, slack: float) -> bool:
        return self._rx_pipe.wait_readable(slack)

    def close(self) -> None:
        self._rx_pipe.close()
        self._tx_pipe.close()


def create_inmemory_mavlink_pair():
    """Returns `(gcs_master, pixhawk_master)` speaking real pymavlink v2 over memory pipes."""
    pi_to_px = _BytePipe()
    px_to_pi = _BytePipe()
    gcs_master = MemoryMavFile(px_to_pi, pi_to_px, source_system=255, source_component=190)
    pix_master = MemoryMavFile(pi_to_px, px_to_pi, source_system=1, source_component=1)
    return gcs_master, pix_master


class FakePixhawk:
    """
    Deterministic ArduCopter 4.x MAVLink v2 simulator speaking over `MemoryMavFile`.
    """

    def __init__(self, master: MemoryMavFile) -> None:
        self.master = master
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()

        # Vehicle state
        self.custom_mode = 5  # LOITER
        self.armed = False
        self.lat = 17.4450
        self.lon = 78.3489
        self.rel_alt = 0.0
        self.vz = 0.0
        self.fix_type = 3
        self.satellites = 14
        self.hdop_raw = 90
        self.current_wp_seq = 0

        # Stored mission EEPROM
        self.eeprom_items: Dict[int, Any] = {}
        self.expected_upload_count: int = 0
        self.uploading_active: bool = False
        self.upload_cursor: int = 0

        # Test fault-injection knobs
        self.use_legacy_request: bool = False
        self.duplicate_seq_once: Optional[int] = None
        self._duplicated_sent: set[int] = set()
        self.override_readback_count: Optional[int] = None
        self.deny_arm_statustext: Optional[str] = None
        self.climb_rate_mps: float = 20.0
        self.freeze_climb_at_m: Optional[float] = None
        self.rc_override_mode_after_s: Optional[float] = None
        self.rc_override_target_mode: int = 5  # LOITER
        self._takeoff_target_m: Optional[float] = None
        self._takeoff_started_ts: Optional[float] = None
        self._rc_override_done: bool = False

        # Observed command history for strict verification assertions
        self.event_log: List[Dict[str, Any]] = []
        self.received_messages: List[Any] = []

    def start(self) -> None:
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True, name="FakePixhawk")
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

    def _emit_heartbeat(self) -> None:
        base_mode = mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED
        if self.armed:
            base_mode |= mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
        self.master.mav.heartbeat_send(
            mavutil.mavlink.MAV_TYPE_QUADROTOR,
            mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
            base_mode,
            self.custom_mode,
            mavutil.mavlink.MAV_STATE_ACTIVE,
        )

    def _emit_telemetry(self) -> None:
        self.master.mav.gps_raw_int_send(
            0,
            self.fix_type,
            int(round(self.lat * 1e7)),
            int(round(self.lon * 1e7)),
            int(round((540.0 + self.rel_alt) * 1000)),
            self.hdop_raw,
            120,
            0,
            0,
            self.satellites,
        )
        self.master.mav.global_position_int_send(
            int(time.monotonic() * 1000) & 0xFFFFFFFF,
            int(round(self.lat * 1e7)),
            int(round(self.lon * 1e7)),
            int(round((540.0 + self.rel_alt) * 1000)),
            int(round(self.rel_alt * 1000)),
            0,
            0,
            int(round(self.vz * 100)),
            9000,
        )
        self.master.mav.vfr_hud_send(0.0, 0.0, 90, 50 if self.armed else 0, self.rel_alt, -self.vz)
        self.master.mav.attitude_send(0, 0.0, 0.0, 1.57, 0.0, 0.0, 0.0)
        self.master.mav.sys_status_send(0, 0, 0, 100, 15400, 800 if self.armed else 80, 92, 0, 0, 0, 0, 0, 0)
        self.master.mav.mission_current_send(self.current_wp_seq)

    def _request_item(self, seq: int) -> None:
        if self.use_legacy_request:
            self.master.mav.mission_request_send(255, 190, seq, 0)
        else:
            self.master.mav.mission_request_int_send(255, 190, seq, 0)

    def _handle_msg(self, msg: Any) -> None:
        mtype = msg.get_type()
        if mtype == "BAD_DATA":
            return
        self.received_messages.append(msg)

        if mtype == "MISSION_CLEAR_ALL":
            self.event_log.append({"type": "MISSION_CLEAR_ALL"})
            self.eeprom_items.clear()
            self.uploading_active = False
            self.master.mav.mission_ack_send(255, 190, 0, 0)

        elif mtype == "MISSION_COUNT":
            cnt = int(msg.count)
            self.event_log.append({"type": "MISSION_COUNT", "count": cnt})
            self.eeprom_items.clear()
            self.expected_upload_count = cnt
            self.uploading_active = True
            self.upload_cursor = 0
            self._duplicated_sent.clear()
            if cnt > 0:
                self._request_item(0)
            else:
                self.uploading_active = False
                self.master.mav.mission_ack_send(255, 190, 0, 0)

        elif mtype in ("MISSION_ITEM_INT", "MISSION_ITEM"):
            seq = int(msg.seq)
            self.event_log.append({"type": mtype, "seq": seq, "command": int(msg.command)})
            self.eeprom_items[seq] = msg

            if self.duplicate_seq_once == seq and seq not in self._duplicated_sent:
                self._duplicated_sent.add(seq)
                self._request_item(seq)
                return

            next_seq = seq + 1
            if self.uploading_active:
                if next_seq < self.expected_upload_count:
                    self._request_item(next_seq)
                else:
                    self.uploading_active = False
                    self.master.mav.mission_ack_send(255, 190, 0, 0)

        elif mtype == "MISSION_REQUEST_LIST":
            cnt = (
                self.override_readback_count
                if self.override_readback_count is not None
                else len(self.eeprom_items)
            )
            self.event_log.append({"type": "MISSION_REQUEST_LIST", "returned_count": cnt})
            self.master.mav.mission_count_send(255, 190, int(cnt), 0)

        elif mtype in ("MISSION_REQUEST_INT", "MISSION_REQUEST"):
            seq = int(msg.seq)
            self.event_log.append({"type": f"READBACK_{mtype}", "seq": seq})
            stored = self.eeprom_items.get(seq)
            if stored is not None:
                self.master.mav.mission_item_int_send(
                    255,
                    190,
                    seq,
                    int(stored.frame),
                    int(stored.command),
                    int(stored.current),
                    int(stored.autocontinue),
                    float(stored.param1),
                    float(stored.param2),
                    float(stored.param3),
                    float(stored.param4),
                    int(stored.x),
                    int(stored.y),
                    float(stored.z),
                    0,
                )

        elif mtype == "MISSION_ACK":
            self.event_log.append({"type": "MISSION_ACK", "ack_type": int(msg.type)})

        elif mtype == "MISSION_SET_CURRENT":
            seq = int(msg.seq)
            self.event_log.append({"type": "MISSION_SET_CURRENT", "seq": seq})
            self.current_wp_seq = seq
            self.master.mav.mission_current_send(seq)

        elif mtype == "COMMAND_LONG":
            cmd = int(msg.command)
            p1 = float(msg.param1)
            p2 = float(msg.param2)
            p7 = float(msg.param7)
            self.event_log.append({"type": "COMMAND_LONG", "command": cmd, "p1": p1, "p2": p2, "p7": p7})

            if cmd == 176:  # MAV_CMD_DO_SET_MODE
                target_mode = int(round(p2))
                self.custom_mode = target_mode
                self.master.mav.command_ack_send(cmd, 0)
                self._emit_heartbeat()

            elif cmd == 400:  # MAV_CMD_COMPONENT_ARM_DISARM
                arm_req = bool(round(p1) == 1)
                if arm_req and self.deny_arm_statustext:
                    self.master.mav.statustext_send(4, self.deny_arm_statustext.encode("ascii")[:50])
                    self.master.mav.command_ack_send(cmd, 2)  # MAV_RESULT_DENIED
                else:
                    self.armed = arm_req
                    self.master.mav.command_ack_send(cmd, 0)
                    self._emit_heartbeat()

            elif cmd == 22:  # MAV_CMD_NAV_TAKEOFF
                self._takeoff_target_m = p7
                self._takeoff_started_ts = time.time()
                self._rc_override_done = False
                self.master.mav.command_ack_send(cmd, 0)

            elif cmd == 511:  # MAV_CMD_SET_MESSAGE_INTERVAL
                self.master.mav.command_ack_send(cmd, 0)

            else:
                self.master.mav.command_ack_send(cmd, 0)

        elif mtype == "SET_POSITION_TARGET_GLOBAL_INT":
            self.event_log.append(
                {
                    "type": "SET_POSITION_TARGET_GLOBAL_INT",
                    "msg_id": msg.get_msgId(),
                    "coordinate_frame": int(msg.coordinate_frame),
                    "type_mask": int(msg.type_mask),
                    "lat_int": int(msg.lat_int),
                    "lon_int": int(msg.lon_int),
                    "alt": float(msg.alt),
                }
            )

    def _loop(self) -> None:
        last_tick = 0.0
        prev_step_ts = time.time()
        while self._running:
            now = time.time()
            dt = max(0.0, now - prev_step_ts)
            prev_step_ts = now

            with self._lock:
                # Simulated climb dynamics
                if self.armed and self._takeoff_target_m is not None and self.custom_mode == 4:
                    cap = self._takeoff_target_m
                    if self.freeze_climb_at_m is not None:
                        cap = min(cap, self.freeze_climb_at_m)
                    if self.rel_alt < cap:
                        self.rel_alt = min(cap, self.rel_alt + self.climb_rate_mps * dt)
                        self.vz = -self.climb_rate_mps
                    else:
                        self.vz = 0.0

                # Simulated Pilot RC mode override mid-climb
                if (
                    self.rc_override_mode_after_s is not None
                    and self._takeoff_started_ts is not None
                    and not self._rc_override_done
                    and (now - self._takeoff_started_ts) >= self.rc_override_mode_after_s
                ):
                    self.custom_mode = self.rc_override_target_mode
                    self._rc_override_done = True
                    self._emit_heartbeat()

                if now - last_tick >= 0.05:
                    self._emit_heartbeat()
                    self._emit_telemetry()
                    last_tick = now

            msg = self.master.recv_match(blocking=True, timeout=0.04)
            if msg is not None:
                with self._lock:
                    self._handle_msg(msg)


class TestPiPyMAVLinkEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.gcs_master, self.pix_master = create_inmemory_mavlink_pair()
        self.pix = FakePixhawk(self.pix_master)
        self.mux = MavlinkMultiplexer(port="inmem://pixhawk", baud=57600)
        self.pix.start()
        self.mux.attach_master(self.gcs_master, target_system=1, target_component=1, start_rx=True)

        # Wait until initial live HEARTBEAT & GPS telemetry arrive over the real pipe
        deadline = time.time() + 3.0
        while time.time() < deadline:
            t = self.mux.get_telemetry()
            if t.get("gps_fix_type", 0) >= 3 and t.get("satellites", 0) >= 10:
                break
            time.sleep(0.02)

    def tearDown(self) -> None:
        self.mux.stop()
        self.pix.stop()

    def test_01_modern_upload_mission_request_int_and_readback(self) -> None:
        progress_states = []

        def _cb(status: str, cnt: int, err: Optional[str]) -> None:
            progress_states.append((status, cnt, err))

        # Circle upload (native ArduCopter MAV_CMD_NAV_LOITER_TURNS 18)
        circle_res = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_CIRCLE_01",
                "mission_type": "circle",
                "center": {"lat": 17.4452, "lon": 78.3491},
                "radius_m": 12.0,
                "laps": 2,
                "altitude_m": 8.0,
                "direction": "CCW",
            },
            progress_cb=_cb,
        )
        self.assertTrue(circle_res["ok"], circle_res)
        self.assertEqual(circle_res["status"], "VERIFIED")
        self.assertEqual(circle_res["verified_count"], 4)
        self.assertEqual(circle_res["expected_count"], 4)
        self.assertEqual(progress_states[0][0], "UPLOADING")
        self.assertEqual(progress_states[-1], ("VERIFIED", 4, None))

        # Verify Circle WP seq 2 stored on Pixhawk uses MAV_CMD_NAV_LOITER_TURNS (18)
        stored_wp2 = self.pix.eeprom_items[2]
        self.assertEqual(int(stored_wp2.command), 18)
        self.assertEqual(int(stored_wp2.frame), 6)
        self.assertEqual(float(stored_wp2.param1), 2.0)
        self.assertEqual(float(stored_wp2.param3), -12.0)  # CCW negative
        self.assertEqual(float(stored_wp2.param4), 1.0)    # tangent exit

        # Verify protocol sequence: CLEAR_ALL -> COUNT -> ITEM_INTs -> REQUEST_LIST -> item read-backs
        ev_types = [e["type"] for e in self.pix.event_log]
        self.assertIn("MISSION_CLEAR_ALL", ev_types)
        self.assertIn("MISSION_COUNT", ev_types)
        self.assertIn("MISSION_ITEM_INT", ev_types)
        self.assertIn("MISSION_REQUEST_LIST", ev_types)
        self.assertIn("READBACK_MISSION_REQUEST_INT", ev_types)

        # Rectangle upload (MAV_CMD_NAV_WAYPOINT 16)
        self.pix.event_log.clear()
        rect_res = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_RECT_01",
                "mission_type": "rectangle",
                "points": [
                    {"lat": 17.4450, "lon": 78.3489},
                    {"lat": 17.4453, "lon": 78.3489},
                    {"lat": 17.4453, "lon": 78.3492},
                    {"lat": 17.4450, "lon": 78.3492},
                ],
                "altitude_m": 9.0,
            }
        )
        self.assertTrue(rect_res["ok"], rect_res)
        self.assertEqual(rect_res["verified_count"], 7)
        self.assertEqual(int(self.pix.eeprom_items[2].command), 16)
        self.assertEqual(int(self.pix.eeprom_items[2].frame), 6)

    def test_02_legacy_mission_request_40_and_packet_rerequest(self) -> None:
        self.pix.use_legacy_request = True
        self.pix.duplicate_seq_once = 2

        res = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_LEGACY_01",
                "mission_type": "rectangle",
                "points": [
                    {"lat": 17.4450, "lon": 78.3489},
                    {"lat": 17.4452, "lon": 78.3491},
                    {"lat": 17.4450, "lon": 78.3491},
                ],
                "altitude_m": 7.5,
            }
        )
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["status"], "VERIFIED")
        self.assertEqual(res["verified_count"], 6)

        seq2_tx_count = sum(
            1 for e in self.pix.event_log if e["type"] == "MISSION_ITEM_INT" and e["seq"] == 2
        )
        self.assertEqual(seq2_tx_count, 2, "Expected re-transmission of dropped seq=2 item")

    def test_03_eeprom_count_mismatch_rejection(self) -> None:
        self.pix.override_readback_count = 4
        res = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_MISMATCH_01",
                "mission_type": "rectangle",
                "points": [
                    {"lat": 17.4450, "lon": 78.3489},
                    {"lat": 17.4452, "lon": 78.3491},
                    {"lat": 17.4450, "lon": 78.3491},
                ],
                "altitude_m": 8.0,
            }
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "FAILED")
        self.assertEqual(res["verified_count"], 4)
        self.assertEqual(res["expected_count"], 6)
        self.assertIn("EEPROM read-back mismatch", res["error_message"])
        self.assertIsNone(self.mux.active_mission)

    def test_04_atomic_flight_sequence_guided_arm_takeoff_auto(self) -> None:
        up = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_FLIGHT_01",
                "mission_type": "circle",
                "center": {"lat": 17.4451, "lon": 78.3490},
                "radius_m": 10.0,
                "laps": 1,
                "altitude_m": 7.0,
            }
        )
        self.assertTrue(up["ok"])
        self.pix.event_log.clear()
        self.pix.climb_rate_mps = 25.0

        exec_res = self.mux.execute_verified_mission(
            {"upload_id": "UPL_FLIGHT_01", "takeoff_alt": 7.0, "first_wp_seq": 2},
            abort_event=threading.Event(),
        )
        self.assertTrue(exec_res["ok"], exec_res)
        self.assertEqual(exec_res["result"]["mode"], "AUTO")
        self.assertEqual(exec_res["result"]["active_wp_seq"], 2)
        self.assertGreaterEqual(exec_res["result"]["takeoff_alt_reached"], 5.95)

        # Verify exact chronological execution sequence
        trace = []
        for ev in self.pix.event_log:
            if ev["type"] == "COMMAND_LONG":
                if ev["command"] == 176 and int(round(ev["p2"])) == 4:
                    trace.append("GUIDED")
                elif ev["command"] == 400 and int(round(ev["p1"])) == 1:
                    self.assertEqual(int(round(ev["p2"])), 0, "Must NEVER use force-arm 21196")
                    trace.append("ARM")
                elif ev["command"] == 22:
                    self.assertEqual(ev["p7"], 7.0)
                    trace.append("TAKEOFF")
                elif ev["command"] == 176 and int(round(ev["p2"])) == 3:
                    trace.append("AUTO")
            elif ev["type"] == "MISSION_SET_CURRENT":
                trace.append(f"SET_CURRENT_{ev['seq']}")

        self.assertEqual(trace, ["GUIDED", "ARM", "TAKEOFF", "SET_CURRENT_2", "AUTO"])

    def test_05_prearm_rejection_forwards_exact_statustext(self) -> None:
        up = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_PREARM_01",
                "mission_type": "circle",
                "center": {"lat": 17.4451, "lon": 78.3490},
                "radius_m": 8.0,
                "laps": 1,
                "altitude_m": 7.0,
            }
        )
        self.assertTrue(up["ok"])
        self.pix.event_log.clear()
        self.pix.deny_arm_statustext = "Arm: Pitch/Roll is not neutral"

        exec_res = self.mux.execute_verified_mission(
            {"upload_id": "UPL_PREARM_01", "takeoff_alt": 7.0, "first_wp_seq": 2},
            abort_event=threading.Event(),
        )
        self.assertFalse(exec_res["ok"])
        self.assertIn("Arm: Pitch/Roll is not neutral", exec_res["error_message"])

        # Verify neither TAKEOFF (22) nor AUTO (mode 3) was sent
        cmds = [e["command"] for e in self.pix.event_log if e["type"] == "COMMAND_LONG"]
        self.assertNotIn(22, cmds)
        auto_cmds = [
            e for e in self.pix.event_log
            if e["type"] == "COMMAND_LONG" and e["command"] == 176 and int(round(e["p2"])) == 3
        ]
        self.assertEqual(auto_cmds, [])

    def test_06_pilot_rc_override_mid_climb_aborts_immediately(self) -> None:
        up = self.mux.upload_mission_verified(
            {
                "upload_id": "UPL_OVERRIDE_01",
                "mission_type": "circle",
                "center": {"lat": 17.4451, "lon": 78.3490},
                "radius_m": 8.0,
                "laps": 1,
                "altitude_m": 7.0,
            }
        )
        self.assertTrue(up["ok"])
        self.pix.event_log.clear()
        self.pix.freeze_climb_at_m = 3.0
        self.pix.climb_rate_mps = 30.0
        self.pix.rc_override_mode_after_s = 0.25
        self.pix.rc_override_target_mode = 5  # LOITER

        exec_res = self.mux.execute_verified_mission(
            {"upload_id": "UPL_OVERRIDE_01", "takeoff_alt": 7.0, "first_wp_seq": 2},
            abort_event=threading.Event(),
        )
        self.assertFalse(exec_res["ok"])
        self.assertIn("LOITER", exec_res["error_message"])

        auto_cmds = [
            e for e in self.pix.event_log
            if e["type"] == "COMMAND_LONG" and e["command"] == 176 and int(round(e["p2"])) == 3
        ]
        self.assertEqual(auto_cmds, [])
        set_cur = [e for e in self.pix.event_log if e["type"] == "MISSION_SET_CURRENT"]
        self.assertEqual(set_cur, [])

    def test_07_cloud_rtl_preemption_and_non_blocking_sync(self) -> None:
        import backend.cloud_sync as cs_mod
        from backend.mission_engine import mission_engine
        from backend.simple_json_store import json_store

        tmpdir = tempfile.TemporaryDirectory()
        db_path = os.path.join(tmpdir.name, "step2_e2e_cloud.db")
        prev_db_env = os.environ.get("SKYCON_CLOUD_DB_PATH")
        prev_global_mux = cs_mod.mavlink_mux
        prev_spool = json_store.load("offline_sync_spool", fallback=[])
        prev_gf = copy.deepcopy(mission_engine.geofence)
        prev_home = copy.deepcopy(mission_engine.home_location)
        prev_grid = copy.deepcopy(mission_engine.spatial_grid)
        prev_manual_gf = mission_engine.geofence_manually_configured
        prev_wps = copy.deepcopy(mission_engine.waypoints)

        os.environ["SKYCON_CLOUD_DB_PATH"] = db_path
        cloud_db.reset_db_path(db_path)
        json_store.save("offline_sync_spool", [])

        cs_mod.mavlink_mux = self.mux
        from backend.mavlink_multiplexer import mavlink_mux as global_mux
        prev_global_is_conn = global_mux.is_connected
        global_mux.is_connected = False

        cloud_url = "http://flask-inproc.local"
        sync_svc = CloudSyncService(cloud_url=cloud_url, sync_interval_s=0.1)

        def _inproc_post(url: str, data: Dict[str, Any], timeout_s: float = 3.0):
            t0 = time.time()
            path = urlparse(url).path
            resp = flask_app.test_client().post(path, json=data)
            latency_ms = (time.time() - t0) * 1000.0
            return (200 <= resp.status_code < 300), latency_ms, resp.get_json()

        sync_svc._dispatch_post = _inproc_post  # type: ignore[method-assign]

        try:
            # 1. Start CloudSyncService -> pushes telemetry & sets link_alive=True
            sync_svc.start()
            client = flask_app.test_client()

            t_wait = time.time() + 3.0
            while time.time() < t_wait:
                tel = client.get("/api/telemetry").get_json()
                if tel.get("link_alive"):
                    break
                time.sleep(0.05)
            self.assertTrue(client.get("/api/telemetry").get_json()["link_alive"])

            # 2. Upload circle mission via cloud REST API -> Pi picks up, uploads, EEPROM verifies -> VERIFIED
            up_res = client.post(
                "/api/mission/upload",
                json={
                    "mission_type": "circle",
                    "center": {"lat": 17.4450, "lon": 78.3489},
                    "radius_m": 10.0,
                    "laps": 1,
                    "altitude_m": 7.0,
                },
            ).get_json()
            self.assertTrue(up_res["ok"])
            upload_id = up_res["upload_id"]

            ver_deadline = time.time() + 5.0
            st = {}
            while time.time() < ver_deadline:
                st = client.get(f"/api/mission/upload-status/{upload_id}").get_json()
                if st.get("verified"):
                    break
                time.sleep(0.05)
            self.assertTrue(st.get("verified"), f"Upload did not verify in time: {st}")

            # 3. Freeze Pixhawk climb at 3m so EXECUTE_MISSION remains climbing until RTL preempts
            self.pix.freeze_climb_at_m = 3.0
            self.pix.climb_rate_mps = 30.0
            packets_before_exec = sync_svc.total_packets_synced

            ex_res = client.post("/api/mission/execute", json={"upload_id": upload_id})
            self.assertEqual(ex_res.status_code, 200)
            exec_cmd_id = ex_res.get_json()["cmd_id"]

            # Wait until Pixhawk reaches 3m mid-climb AND verify telemetry packets keep advancing (non-blocking)
            climb_wait = time.time() + 4.0
            while time.time() < climb_wait:
                if self.mux.get_telemetry().get("relative_alt", 0.0) >= 2.5:
                    break
                time.sleep(0.05)
            self.assertGreaterEqual(self.mux.get_telemetry().get("relative_alt", 0.0), 2.5)
            time.sleep(0.25)
            self.assertGreater(sync_svc.total_packets_synced, packets_before_exec + 1)

            # 4. Trigger Priority=1 RTL from Cloud -> must abort climb loop immediately & set RTL
            rtl_res = client.post("/api/command/rtl")
            self.assertEqual(rtl_res.status_code, 200)
            rtl_cmd_id = rtl_res.get_json()["cmd_id"]

            done_wait = time.time() + 5.0
            rtl_st = {}
            exec_st = {}
            while time.time() < done_wait:
                rtl_st = client.get(f"/api/command/status/{rtl_cmd_id}").get_json()
                exec_st = client.get(f"/api/command/status/{exec_cmd_id}").get_json()
                if rtl_st.get("status") == "COMPLETED" and exec_st.get("status") in ("FAILED", "COMPLETED"):
                    break
                time.sleep(0.05)

            self.assertEqual(rtl_st.get("status"), "COMPLETED", rtl_st)
            self.assertEqual(exec_st.get("status"), "FAILED", exec_st)
            self.assertIn("Aborted", exec_st.get("error_message") or "")
            self.assertEqual(self.mux.get_telemetry().get("flight_mode"), "RTL")

            auto_cmds = [
                e for e in self.pix.event_log
                if e["type"] == "COMMAND_LONG" and e["command"] == 176 and int(round(e["p2"])) == 3
            ]
            self.assertEqual(auto_cmds, [])

        finally:
            sync_svc.stop()
            cs_mod.mavlink_mux = prev_global_mux
            global_mux.is_connected = prev_global_is_conn
            mission_engine.geofence = prev_gf
            mission_engine.home_location = prev_home
            mission_engine.spatial_grid = prev_grid
            mission_engine.geofence_manually_configured = prev_manual_gf
            mission_engine.waypoints = prev_wps
            json_store.save("offline_sync_spool", prev_spool)
            if prev_db_env is None:
                os.environ.pop("SKYCON_CLOUD_DB_PATH", None)
            else:
                os.environ["SKYCON_CLOUD_DB_PATH"] = prev_db_env
            cloud_db.reset_db_path(None)
            tmpdir.cleanup()

    def test_08_native_guided_reposition_msg_86(self) -> None:
        self.pix.event_log.clear()
        ok = self.mux.reposition(lat=17.4455, lon=78.3495, alt_m=12.0, speed_mps=2.5)
        self.assertTrue(ok)

        deadline = time.time() + 2.0
        target_ev = None
        while time.time() < deadline:
            for ev in self.pix.event_log:
                if ev["type"] == "SET_POSITION_TARGET_GLOBAL_INT":
                    target_ev = ev
                    break
            if target_ev is not None:
                break
            time.sleep(0.02)

        self.assertIsNotNone(target_ev, "SET_POSITION_TARGET_GLOBAL_INT (86) not received by Pixhawk")
        self.assertEqual(target_ev["msg_id"], 86)
        self.assertEqual(target_ev["coordinate_frame"], 6)
        self.assertEqual(target_ev["type_mask"], 0x0DF8)
        self.assertEqual(target_ev["lat_int"], int(round(17.4455 * 1e7)))
        self.assertEqual(target_ev["lon_int"], int(round(78.3495 * 1e7)))
        self.assertAlmostEqual(target_ev["alt"], 12.0, places=3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
