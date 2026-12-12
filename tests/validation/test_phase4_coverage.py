"""
Phase 4 Coverage Search Planner Tests:
1. Geometry: no waypoint outside boundary, rotated arena, correct lane count & 20-30% overlap
2. QR GSD guard: >= 4 px/module auto-adjusts altitude and emits warning
3. Time budget warning when > 150s (2.5 min)
4. QGC WPL 110 .waypoints export
5. SITL uploads generated pattern with EEPROM read-back and executes AUTO search
"""

from __future__ import annotations

import socket
import threading
import time
import unittest

from pymavlink import mavutil
from pymavlink.dialects.v20 import ardupilotmega as apm

from backend.arena_config import load_arena_config
from backend.coverage_planner import CoveragePlanner
from backend.coverage_tracker import CoverageTracker
from backend.mavlink_multiplexer import MavlinkMultiplexer
from backend.supervisor import MissionSupervisor, SupervisorState


def _free_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _SitlMissionVehicle:
    """In-process MAVLink v2 TCP SITL supporting full MISSION upload + readback + AUTO."""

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

        self.custom_mode = 5
        self.armed = False
        self.rel_alt = 0.0
        self.target_alt = 0.0
        self.lat = 17.3850
        self.lon = 78.4867
        self.expected_count = 0
        self.stored_items: dict[int, dict] = {}
        self.current_seq = 0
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
        wp_idx = 2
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
                    if mtype == "MISSION_CLEAR_ALL":
                        self.stored_items.clear()
                        self.expected_count = 0
                        self._send(self.mav.mission_ack_encode(255, 190, 0, 0))
                    elif mtype == "MISSION_COUNT":
                        self.expected_count = int(msg.count)
                        self.stored_items.clear()
                        if self.expected_count > 0:
                            self._send(self.mav.mission_request_int_encode(255, 190, 0, 0))
                    elif mtype == "MISSION_ITEM_INT":
                        seq = int(msg.seq)
                        self.stored_items[seq] = {
                            "seq": seq,
                            "command": int(msg.command),
                            "frame": int(msg.frame),
                            "x": int(msg.x),
                            "y": int(msg.y),
                            "z": float(msg.z),
                        }
                        if seq + 1 < self.expected_count:
                            self._send(self.mav.mission_request_int_encode(255, 190, seq + 1, 0))
                        else:
                            self._send(self.mav.mission_ack_encode(255, 190, 0, 0))
                    elif mtype == "MISSION_REQUEST_LIST":
                        self._send(self.mav.mission_count_encode(255, 190, len(self.stored_items), 0))
                    elif mtype == "MISSION_REQUEST_INT":
                        seq = int(msg.seq)
                        it = self.stored_items.get(seq)
                        if it:
                            self._send(
                                self.mav.mission_item_int_encode(
                                    255, 190, seq, it["frame"], it["command"],
                                    1 if seq == 0 else 0, 1,
                                    0, 0, 0, 0, it["x"], it["y"], it["z"], 0
                                )
                            )
                    elif mtype == "MISSION_SET_CURRENT":
                        self.current_seq = int(msg.seq)
                        wp_idx = self.current_seq
                        self._send(self.mav.mission_current_encode(self.current_seq))
                    elif mtype == "COMMAND_LONG":
                        cmd = int(msg.command)
                        if cmd == 176:
                            self.custom_mode = int(msg.param2)
                            if self.custom_mode == 6:
                                self.target_alt = 0.0
                        elif cmd == 400:
                            self.armed = bool(msg.param1 >= 0.5)
                        elif cmd == 22:
                            self.target_alt = float(msg.param7)
                        self._send(self.mav.command_ack_encode(cmd, 0))
            except socket.timeout:
                pass
            except OSError:
                self.conn = None
                continue

            now = time.monotonic()
            if now - last_tx >= 0.04:
                last_tx = now
                if self.armed and self.custom_mode in (4, 3):
                    if self.rel_alt < self.target_alt:
                        self.rel_alt = min(self.target_alt, self.rel_alt + 0.4)
                    if self.custom_mode == 3 and wp_idx in self.stored_items:
                        tgt = self.stored_items[wp_idx]
                        if tgt["command"] == 16 and tgt["x"] != 0:
                            self.lat = tgt["x"] / 1e7
                            self.lon = tgt["y"] / 1e7
                            wp_idx += 1
                elif self.custom_mode == 6:
                    self.rel_alt = max(0.0, self.rel_alt - 0.5)

                boot_ms = int((now - t0) * 1000)
                base_mode = mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED
                if self.armed:
                    base_mode |= mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED

                self._send(self.mav.heartbeat_encode(2, 3, base_mode, self.custom_mode, 4))
                self._send(
                    self.mav.global_position_int_encode(
                        boot_ms, int(self.lat * 1e7), int(self.lon * 1e7),
                        550000 + int(self.rel_alt * 1000), int(self.rel_alt * 1000), 0, 0, 0, 9000
                    )
                )
                self._send(self.mav.gps_raw_int_encode(boot_ms * 1000, 3, int(self.lat * 1e7), int(self.lon * 1e7), 550000, 100, 100, 0, 0, 12))
                self._send(self.mav.sys_status_encode(0, 0, 0, 0, 15200, 100, 85, 0, 0, 0, 0, 0, 0))
                self._send(self.mav.rc_channels_encode(boot_ms, 8, 1500, 1500, 1000, 1500, 1500, 1500, 1500, 1500, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 200))


class TestPhase4CoveragePlanner(unittest.TestCase):
    def test_rectangle_geometry_overlap_and_boundary_containment(self) -> None:
        planner = CoveragePlanner(camera_hfov_deg=68.0, camera_vfov_deg=54.0, safety_margin_m=1.5)
        plan = planner.plan_arena_rectangle(
            center_lat=17.3850,
            center_lon=78.4867,
            width_m=30.0,
            length_m=20.0,
            heading_deg=35.0,
            altitude_m=3.0,
            speed_mps=1.8,
            overlap_ratio=0.25,
            qr_side_m=0.25,
        )
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["overlap_ratio"], 0.25)
        self.assertGreaterEqual(plan["lane_count"], 6)
        self.assertGreaterEqual(plan["qr_gsd"]["px_per_module"], 4.0)

        for wp in plan["scan_waypoints"]:
            self.assertLessEqual(abs(wp["local_x_m"]), (30.0 / 2.0) - 1.5 + 1e-6)
            self.assertLessEqual(abs(wp["local_y_m"]), (20.0 / 2.0) - 1.5 + 1e-6)

        self.assertTrue(plan["qgc_waypoints"].startswith("QGC WPL 110"))
        self.assertEqual(plan["upload_payload"]["first_wp_seq"], 2)

    def test_qr_gsd_auto_lowers_altitude_and_warns(self) -> None:
        planner = CoveragePlanner(camera_hfov_deg=68.0, camera_vfov_deg=54.0)
        plan = planner.plan_arena_rectangle(
            center_lat=17.3850,
            center_lon=78.4867,
            width_m=30.0,
            length_m=20.0,
            altitude_m=12.0,
            qr_side_m=0.25,
            camera_width_px=1280,
        )
        self.assertTrue(plan["qr_gsd"]["adjusted"])
        self.assertLess(plan["effective_alt_m"], 12.0)
        self.assertGreaterEqual(plan["qr_gsd"]["px_per_module"], 4.0)
        self.assertTrue(any("QR GSD check" in w for w in plan["warnings"]))

    def test_time_budget_warning(self) -> None:
        planner = CoveragePlanner()
        plan = planner.plan_arena_rectangle(
            center_lat=17.3850,
            center_lon=78.4867,
            width_m=100.0,
            length_m=80.0,
            altitude_m=3.0,
            speed_mps=1.2,
            search_budget_s=150.0,
        )
        self.assertFalse(plan["within_budget"])
        self.assertTrue(any("exceeds target budget" in w for w in plan["warnings"]))

    def test_sitl_flies_generated_coverage_pattern_and_tracks_coverage(self) -> None:
        planner = CoveragePlanner(camera_hfov_deg=68.0, camera_vfov_deg=54.0)
        plan = planner.plan_arena_rectangle(
            center_lat=17.3850,
            center_lon=78.4867,
            width_m=20.0,
            length_m=15.0,
            altitude_m=3.0,
            speed_mps=2.0,
        )

        tracker = CoverageTracker(cell_size_m=2.0, camera_hfov_deg=68.0, camera_vfov_deg=54.0)
        tracker.initialize_grid([(c["lat"], c["lon"]) for c in plan["boundary_corners"]])

        port = _free_tcp_port()
        sitl = _SitlMissionVehicle(port)
        sitl.start()
        mux = MavlinkMultiplexer()
        mux.enable_sim(f"tcp:127.0.0.1:{port}")
        mux.subscribe(
            lambda snap: tracker.update_coverage(
                float(snap.get("lat", 0.0)),
                float(snap.get("lon", 0.0)),
                float(snap.get("relative_alt", 0.0)),
                float(snap.get("heading", 0.0)),
            )
        )
        mux.start()

        cfg = load_arena_config()
        sup = MissionSupervisor(mux=mux, arena_config=cfg, report_hold_s=0.2, safety_tick_s=0.03)
        sup.start_background()
        try:
            deadline = time.monotonic() + 6.0
            while sup.state != SupervisorState.WAIT_START and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertEqual(sup.state, SupervisorState.WAIT_START)

            res = sup.start_mission(search_mission_payload=plan["upload_payload"])
            self.assertTrue(res["ok"])

            deadline_auto = time.monotonic() + 8.0
            while sup.expected_mode != "AUTO" and time.monotonic() < deadline_auto:
                time.sleep(0.03)
            self.assertEqual(sup.expected_mode, "AUTO")
            self.assertGreaterEqual(len(sitl.stored_items), 5)

            time.sleep(0.6)
            cov = tracker.get_status()
            self.assertGreater(cov["coverage_pct"], 0.0)

            sup.notify_qr_decoded("64", raw_payload="64")
            deadline_done = time.monotonic() + 6.0
            while sup.state != SupervisorState.COMPLETED and time.monotonic() < deadline_done:
                time.sleep(0.03)
            self.assertEqual(sup.state, SupervisorState.COMPLETED)
        finally:
            sup.stop()
            mux.stop()
            sitl.stop()


if __name__ == "__main__":
    unittest.main()
