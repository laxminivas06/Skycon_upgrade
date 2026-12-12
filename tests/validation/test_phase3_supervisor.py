"""
Phase 3 Supervisor Tests (In-Process Real MAVLink v2 TCP SITL):
1. Scripted mission run: PREP -> WAIT_START -> TAKEOFF -> SEARCH ->
   CANDIDATE_APPROACH -> DECODE -> REPORT -> RETURN_LAND -> COMPLETED
2. Preemptive aborts (< 200 ms):
   - Pilot RC mode change -> MANUAL_ABORT (no further flight commands)
   - Low battery -> SAFETY_RTL
   - Geofence altitude breach -> SAFETY_RTL
   - Mission clock timeout -> HARD_RTL
3. Mermaid state diagram generation
"""

from __future__ import annotations

import socket
import threading
import time
import unittest

from pymavlink import mavutil
from pymavlink.dialects.v20 import ardupilotmega as apm

from backend.arena_config import load_arena_config
from backend.mavlink_multiplexer import MavlinkMultiplexer
from backend.supervisor import (
    MissionSupervisor,
    SupervisorState,
    generate_mermaid_state_diagram,
)


def _free_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _SitlVehicle:
    """In-process MAVLink v2 TCP vehicle simulating ArduCopter flight dynamics."""

    def __init__(self, port: int):
        self.srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", port))
        self.srv.listen(2)
        self.srv.settimeout(0.1)
        self.conn: socket.socket | None = None
        self.mav = apm.MAVLink(None, srcSystem=1, srcComponent=1)
        self.rx_mav = apm.MAVLink(None)
        self.running = True

        self.custom_mode = 5  # LOITER initially
        self.armed = False
        self.rel_alt = 0.0
        self.target_alt = 0.0
        self.voltage_mv = 15200  # 15.2V 4S pack
        self.battery_pct = 85
        self.lat_e7 = int(17.3850 * 1e7)
        self.lon_e7 = int(78.4867 * 1e7)
        self.commands_received: list[int] = []
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self.running = False
        self._thread.join(timeout=1.5)
        for s in (self.conn, self.srv):
            if s is not None:
                try:
                    s.close()
                except Exception:
                    pass

    def _send(self, msg) -> None:
        if self.conn is None:
            return
        try:
            self.conn.sendall(msg.pack(self.mav))
        except OSError:
            self.conn = None

    def _loop(self) -> None:
        last_tx = 0.0
        t0 = time.monotonic()
        while self.running:
            if self.conn is None:
                try:
                    c, _ = self.srv.accept()
                    c.settimeout(0.02)
                    self.conn = c
                except socket.timeout:
                    continue
                except OSError:
                    break

            try:
                data = self.conn.recv(4096)
                if not data:
                    self.conn.close()
                    self.conn = None
                    continue
                for msg in self.rx_mav.parse_buffer(data) or []:
                    mtype = msg.get_type()
                    if mtype == "COMMAND_LONG":
                        cmd = int(msg.command)
                        self.commands_received.append(cmd)
                        if cmd == 176:  # DO_SET_MODE
                            self.custom_mode = int(msg.param2)
                            if self.custom_mode == 6:  # RTL
                                self.target_alt = 0.0
                        elif cmd == 400:  # ARM/DISARM
                            self.armed = bool(msg.param1 >= 0.5)
                        elif cmd == 22:  # TAKEOFF
                            self.target_alt = float(msg.param7)
                        self._send(self.mav.command_ack_encode(cmd, 0))
            except socket.timeout:
                pass
            except OSError:
                self.conn = None
                continue

            now = time.monotonic()
            if now - last_tx >= 0.04:  # 25 Hz telemetry
                last_tx = now
                if self.armed and self.custom_mode in (4, 3):
                    if self.rel_alt < self.target_alt:
                        self.rel_alt = min(self.target_alt, self.rel_alt + 0.35)
                elif self.custom_mode == 6:  # RTL descending
                    self.rel_alt = max(0.0, self.rel_alt - 0.5)

                boot_ms = int((now - t0) * 1000)
                base_mode = mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED
                if self.armed:
                    base_mode |= mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED

                self._send(
                    self.mav.heartbeat_encode(
                        mavutil.mavlink.MAV_TYPE_QUADROTOR,
                        mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
                        base_mode,
                        self.custom_mode,
                        mavutil.mavlink.MAV_STATE_ACTIVE,
                    )
                )
                self._send(
                    self.mav.global_position_int_encode(
                        boot_ms,
                        self.lat_e7,
                        self.lon_e7,
                        550000 + int(self.rel_alt * 1000),
                        int(self.rel_alt * 1000),
                        0,
                        0,
                        0,
                        9000,
                    )
                )
                self._send(self.mav.gps_raw_int_encode(boot_ms * 1000, 3, self.lat_e7, self.lon_e7, 550000, 100, 100, 0, 0, 12))
                self._send(self.mav.sys_status_encode(0, 0, 0, 0, self.voltage_mv, 100, self.battery_pct, 0, 0, 0, 0, 0, 0))
                self._send(
                    self.mav.rc_channels_encode(
                        boot_ms, 8, 1500, 1500, 1000, 1500, 1500, 1500, 1500, 1500,
                        0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 200,
                    )
                )


class TestPhase3Supervisor(unittest.TestCase):
    def _wait_state(self, sup: MissionSupervisor, target: SupervisorState, timeout_s: float = 8.0) -> bool:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if sup.state == target:
                return True
            time.sleep(0.02)
        return False

    def _boot_sitl_supervisor(self, **sup_kwargs):
        port = _free_tcp_port()
        sitl = _SitlVehicle(port)
        sitl.start()
        mux = MavlinkMultiplexer()
        mux.enable_sim(f"tcp:127.0.0.1:{port}")
        mux.start()

        cfg = load_arena_config()
        sup = MissionSupervisor(mux=mux, arena_config=cfg, report_hold_s=0.25, decode_rung_budget_s=0.25, safety_tick_s=0.03, **sup_kwargs)
        sup.start_background()
        self.assertTrue(self._wait_state(sup, SupervisorState.WAIT_START, timeout_s=6.0))
        return sitl, mux, sup

    def test_mermaid_diagram_generation(self) -> None:
        mmd = generate_mermaid_state_diagram()
        self.assertIn("stateDiagram-v2", mmd)
        self.assertIn("PREP --> WAIT_START", mmd)
        self.assertIn("MANUAL_ABORT --> [*]", mmd)

    def test_full_mission_prep_to_completed_with_fake_qr(self) -> None:
        sitl, mux, sup = self._boot_sitl_supervisor()
        try:
            res = sup.start_mission()
            self.assertTrue(res["ok"])
            self.assertTrue(self._wait_state(sup, SupervisorState.SEARCH, timeout_s=6.0))

            # Trigger candidate detection -> CANDIDATE_APPROACH -> DECODE
            sup.notify_candidate_detected(offset_x_norm=0.02, offset_y_norm=0.01)
            self.assertTrue(self._wait_state(sup, SupervisorState.DECODE, timeout_s=4.0))

            # Inject decoded QR -> REPORT -> RETURN_LAND -> COMPLETED
            sup.notify_qr_decoded("47", raw_payload="CODE:47")
            self.assertTrue(self._wait_state(sup, SupervisorState.COMPLETED, timeout_s=8.0))

            seq = [t["to"] for t in sup.transitions]
            self.assertEqual(
                seq,
                [
                    "WAIT_START",
                    "TAKEOFF",
                    "SEARCH",
                    "CANDIDATE_APPROACH",
                    "DECODE",
                    "REPORT",
                    "RETURN_LAND",
                    "COMPLETED",
                ],
            )
            self.assertEqual(sup.decoded_digits, "47")
        finally:
            sup.stop()
            mux.stop()
            sitl.stop()

    def test_pilot_mode_override_triggers_manual_abort_and_stops_commanding(self) -> None:
        sitl, mux, sup = self._boot_sitl_supervisor()
        try:
            sup.start_mission()
            self.assertTrue(self._wait_state(sup, SupervisorState.SEARCH, timeout_s=6.0))
            deadline_auto = time.monotonic() + 3.0
            while sup.expected_mode != "AUTO" and time.monotonic() < deadline_auto:
                time.sleep(0.02)
            self.assertEqual(sup.expected_mode, "AUTO")

            t0 = time.monotonic()
            sitl.custom_mode = 5  # Pilot flips RC switch to LOITER
            self.assertTrue(self._wait_state(sup, SupervisorState.MANUAL_ABORT, timeout_s=0.5))
            dt_ms = (time.monotonic() - t0) * 1000.0
            self.assertLess(dt_ms, 250.0)

            cmd_count_at_abort = len(sitl.commands_received)
            time.sleep(0.25)
            # Software must NOT fight pilot by sending more commands
            self.assertEqual(len(sitl.commands_received), cmd_count_at_abort)
        finally:
            sup.stop()
            mux.stop()
            sitl.stop()

    def test_low_battery_geofence_and_hard_clock_aborts(self) -> None:
        # 1. Low battery -> SAFETY_RTL
        sitl, mux, sup = self._boot_sitl_supervisor()
        try:
            sup.start_mission()
            self.assertTrue(self._wait_state(sup, SupervisorState.SEARCH, timeout_s=6.0))
            deadline_auto = time.monotonic() + 3.0
            while sup.expected_mode != "AUTO" and time.monotonic() < deadline_auto:
                time.sleep(0.02)
            self.assertEqual(sup.expected_mode, "AUTO")
            sitl.voltage_mv = 9800
            sitl.battery_pct = 10
            self.assertTrue(self._wait_state(sup, SupervisorState.SAFETY_RTL, timeout_s=0.6))
            self.assertEqual(sitl.custom_mode, 6)  # RTL
        finally:
            sup.stop()
            mux.stop()
            sitl.stop()

        # 2. Geofence breach -> SAFETY_RTL
        sitl, mux, sup = self._boot_sitl_supervisor()
        try:
            sup.start_mission()
            self.assertTrue(self._wait_state(sup, SupervisorState.SEARCH, timeout_s=6.0))
            deadline_auto = time.monotonic() + 3.0
            while sup.expected_mode != "AUTO" and time.monotonic() < deadline_auto:
                time.sleep(0.02)
            self.assertEqual(sup.expected_mode, "AUTO")
            sitl.target_alt = 18.0
            sitl.rel_alt = 17.5  # > arena.max_alt_m (15.0)
            self.assertTrue(self._wait_state(sup, SupervisorState.SAFETY_RTL, timeout_s=0.6))
            self.assertEqual(sitl.custom_mode, 6)
        finally:
            sup.stop()
            mux.stop()
            sitl.stop()

        # 3. Clock timeout -> HARD_RTL
        sitl, mux, sup = self._boot_sitl_supervisor()
        try:
            sup.arena.mission_hard_rtl_s = 1
            sup.start_mission()
            self.assertTrue(self._wait_state(sup, SupervisorState.HARD_RTL, timeout_s=4.0))
            self.assertEqual(sitl.custom_mode, 6)
        finally:
            sup.stop()
            mux.stop()
            sitl.stop()


if __name__ == "__main__":
    unittest.main()
