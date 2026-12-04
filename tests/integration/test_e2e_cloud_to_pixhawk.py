"""
Step 4 End-to-End Integration Test Suite:
Wires all three live SKYCON layers together over real localhost HTTP + real MAVLink v2:
  - Tier 1 (Cloud Relay): Actual Flask WSGI `backend/main.py` backed by isolated SQLite WAL (`cloud_db`).
  - Tier 2 (Raspberry Pi 4): Actual `CloudSyncService` (0.1s sync) + `MavlinkMultiplexer` (`pymavlink` v2).
  - Tier 3 (Pixhawk 2.4.8): Real MAVLink v2 `FakePixhawk` simulator attached via in-memory byte pipes.
Zero mocked business logic between Cloud and Pi.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import os
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from typing import Any, Dict, Tuple

from werkzeug.serving import make_server

import backend.cloud_sync as cs_mod
from backend.cloud_db import DEFAULT_CLOUD_DB_PATH, cloud_db
from backend.cloud_sync import CloudSyncService
from backend.main import app as flask_app
from backend.mavlink_multiplexer import MavlinkMultiplexer
from backend.mavlink_multiplexer import mavlink_mux as global_mux
from backend.mission_engine import mission_engine
from backend.simple_json_store import json_store
from tests.validation.test_pi_pymavlink_engine import (
    FakePixhawk,
    create_inmemory_mavlink_pair,
)


class TestE2ECloudToPixhawk(unittest.TestCase):
    """Full 3-tier E2E integration verification across Cloud REST, RPi 4, and Pixhawk 2.4.8."""

    def setUp(self) -> None:
        logging.getLogger("werkzeug").setLevel(logging.ERROR)

        self._prev_db_env = os.environ.get("SKYCON_CLOUD_DB_PATH")
        self._prev_http_proxy = os.environ.pop("http_proxy", None)
        self._prev_HTTP_PROXY = os.environ.pop("HTTP_PROXY", None)
        self._prev_https_proxy = os.environ.pop("https_proxy", None)
        self._prev_HTTPS_PROXY = os.environ.pop("HTTPS_PROXY", None)
        self._prev_no_proxy = os.environ.get("no_proxy")
        self._prev_NO_PROXY = os.environ.get("NO_PROXY")
        os.environ["no_proxy"] = "127.0.0.1,localhost"
        os.environ["NO_PROXY"] = "127.0.0.1,localhost"
        self._direct_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self._prev_cs_mux = cs_mod.mavlink_mux
        self._prev_global_is_conn = global_mux.is_connected
        self._prev_global_is_sim = global_mux.is_simulation
        self._prev_spool = json_store.load("offline_sync_spool", fallback=[])
        self._prev_gf = copy.deepcopy(mission_engine.geofence)
        self._prev_home = copy.deepcopy(mission_engine.home_location)
        self._prev_grid = copy.deepcopy(mission_engine.spatial_grid)
        self._prev_manual_gf = mission_engine.geofence_manually_configured
        self._prev_wps = copy.deepcopy(mission_engine.waypoints)

        self._tmpdir = tempfile.TemporaryDirectory()
        self._db_path = os.path.join(self._tmpdir.name, "e2e_skycon_cloud.db")
        os.environ["SKYCON_CLOUD_DB_PATH"] = self._db_path
        cloud_db.reset_db_path(self._db_path)
        json_store.save("offline_sync_spool", [])

        # Keep Tier 1 (Flask Cloud Relay) strictly decoupled from direct MAVLink
        global_mux.is_connected = False
        global_mux.is_simulation = False

        # Tier 3: Fake Pixhawk over real MAVLink v2 byte pipes
        gcs_master, pix_master = create_inmemory_mavlink_pair()
        self.pix = FakePixhawk(pix_master)
        self.pix.start()

        # Tier 2: Independent Raspberry Pi MavlinkMultiplexer + CloudSyncService
        self.pi_mux = MavlinkMultiplexer()
        self.pi_mux.attach_master(gcs_master, target_system=1, target_component=1, start_rx=True)
        cs_mod.mavlink_mux = self.pi_mux

        # Wait briefly for initial FakePixhawk GPS + heartbeat into Pi mux
        deadline = time.time() + 3.0
        while time.time() < deadline:
            tel = self.pi_mux.get_telemetry()
            if tel.get("connected") and int(tel.get("satellites", 0) or 0) >= 10:
                break
            time.sleep(0.02)

        # Tier 1: Real HTTP WSGI server hosting backend/main.py on ephemeral loopback port
        self.httpd = make_server("127.0.0.1", 0, flask_app, threaded=True)
        self.base_url = f"http://127.0.0.1:{self.httpd.server_port}"
        self.http_thread = threading.Thread(
            target=self.httpd.serve_forever, daemon=True, name="E2EFlaskHTTP"
        )
        self.http_thread.start()

        self.sync_svc = CloudSyncService(cloud_url=self.base_url, sync_interval_s=0.1)
        self.sync_svc.start()

    def tearDown(self) -> None:
        try:
            self.sync_svc.stop()
        except Exception:
            pass
        try:
            self.pi_mux.stop()
        except Exception:
            pass
        try:
            self.pix.stop()
        except Exception:
            pass
        try:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.http_thread.join(timeout=2.0)
        except Exception:
            pass

        cs_mod.mavlink_mux = self._prev_cs_mux
        global_mux.is_connected = self._prev_global_is_conn
        global_mux.is_simulation = self._prev_global_is_sim

        mission_engine.geofence = self._prev_gf
        mission_engine.home_location = self._prev_home
        mission_engine.spatial_grid = self._prev_grid
        mission_engine.geofence_manually_configured = self._prev_manual_gf
        mission_engine.waypoints = self._prev_wps
        json_store.save("offline_sync_spool", self._prev_spool)

        for k, prev in (
            ("http_proxy", self._prev_http_proxy),
            ("HTTP_PROXY", self._prev_HTTP_PROXY),
            ("https_proxy", self._prev_https_proxy),
            ("HTTPS_PROXY", self._prev_HTTPS_PROXY),
            ("no_proxy", self._prev_no_proxy),
            ("NO_PROXY", self._prev_NO_PROXY),
        ):
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev

        if self._prev_db_env is None:
            os.environ.pop("SKYCON_CLOUD_DB_PATH", None)
        else:
            os.environ["SKYCON_CLOUD_DB_PATH"] = self._prev_db_env
        cloud_db.reset_db_path(self._prev_db_env or DEFAULT_CLOUD_DB_PATH)
        self._tmpdir.cleanup()

    # ------------------------------------------------------------------
    # HTTP Client Helpers (Browser Equivalent over Real TCP/HTTP)
    # ------------------------------------------------------------------

    def _http_get(self, path: str, timeout_s: float = 4.0) -> Tuple[int, Dict[str, Any]]:
        req = urllib.request.Request(f"{self.base_url}{path}", method="GET")
        try:
            with self._direct_opener.open(req, timeout=timeout_s) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            try:
                return err.code, json.loads(raw)
            except Exception:
                return err.code, {"raw": raw}

    def _http_post(
        self, path: str, body: Dict[str, Any], timeout_s: float = 4.0
    ) -> Tuple[int, Dict[str, Any]]:
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self._direct_opener.open(req, timeout=timeout_s) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            try:
                return err.code, json.loads(raw)
            except Exception:
                return err.code, {"raw": raw}

    def _wait_for_link_alive(self, timeout_s: float = 5.0) -> Dict[str, Any]:
        deadline = time.time() + timeout_s
        last_body: Dict[str, Any] = {}
        while time.time() < deadline:
            code, body = self._http_get("/api/telemetry")
            last_body = body
            if code == 200 and body.get("link_alive") is True:
                data = body.get("data", {})
                if data.get("connected") is True and int(data.get("satellites", 0) or 0) >= 10:
                    return body
            time.sleep(0.05)
        self.fail(f"Timed out waiting for live cloud telemetry: {last_body}")
        return last_body

    def _upload_and_wait_verified(
        self, payload: Dict[str, Any], timeout_s: float = 8.0
    ) -> Dict[str, Any]:
        code, up = self._http_post("/api/mission/upload", payload)
        self.assertEqual(code, 200, up)
        upload_id = up["upload_id"]
        self.assertEqual(up["status"], "QUEUED")

        deadline = time.time() + timeout_s
        last_rec: Dict[str, Any] = {}
        while time.time() < deadline:
            s_code, s_body = self._http_get(f"/api/mission/upload-status/{upload_id}")
            self.assertEqual(s_code, 200, s_body)
            last_rec = s_body
            if s_body.get("status") in ("VERIFIED", "FAILED"):
                break
            time.sleep(0.05)

        self.assertEqual(last_rec.get("status"), "VERIFIED", last_rec)
        self.assertTrue(last_rec.get("verified"), last_rec)
        self.assertEqual(
            int(last_rec.get("verified_count", -1)),
            int(last_rec.get("expected_count", -2)),
            last_rec,
        )
        return last_rec

    def _poll_command_done(
        self, cmd_id: str, timeout_s: float = 10.0
    ) -> Dict[str, Any]:
        deadline = time.time() + timeout_s
        last_cmd: Dict[str, Any] = {}
        while time.time() < deadline:
            code, body = self._http_get(f"/api/command/status/{cmd_id}")
            self.assertEqual(code, 200, body)
            last_cmd = body
            if body.get("status") in ("COMPLETED", "FAILED", "EXPIRED"):
                return body
            time.sleep(0.05)
        self.fail(f"Timed out waiting for command {cmd_id}: {last_cmd}")
        return last_cmd

    @staticmethod
    def _extract_flight_trace(event_log) -> list[str]:
        trace = []
        for ev in event_log:
            if ev["type"] == "COMMAND_LONG":
                if ev["command"] == 176 and int(round(ev["p2"])) == 4:
                    trace.append("GUIDED")
                elif ev["command"] == 400 and int(round(ev["p1"])) == 1:
                    if int(round(ev["p2"])) != 0:
                        trace.append(f"FORCE_ARM_{int(round(ev['p2']))}")
                    else:
                        trace.append("ARM")
                elif ev["command"] == 22:
                    trace.append("TAKEOFF")
                elif ev["command"] == 176 and int(round(ev["p2"])) == 3:
                    trace.append("AUTO")
            elif ev["type"] == "MISSION_SET_CURRENT":
                trace.append(f"SET_CURRENT_{ev['seq']}")
        return trace

    # ------------------------------------------------------------------
    # E2E Flows 1 - 6
    # ------------------------------------------------------------------

    def test_01_circle_mission_end_to_end(self) -> None:
        self._wait_for_link_alive()

        ver = self._upload_and_wait_verified(
            {
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "altitude_m": 7.0,
                "laps": 1,
                "direction": "CW",
            }
        )
        self.assertEqual(ver["verified_count"], 15)
        self.assertEqual(len(self.pix.eeprom_items), 15)
        self.assertEqual(int(self.pix.eeprom_items[0].command), 16)
        self.assertEqual(int(self.pix.eeprom_items[0].frame), 0)
        self.assertEqual(int(self.pix.eeprom_items[1].command), 22)
        self.assertEqual(int(self.pix.eeprom_items[1].frame), 6)
        self.assertAlmostEqual(float(self.pix.eeprom_items[1].z), 7.0, places=3)
        # 12 perimeter NAV_WAYPOINT (16) items forming 8.0m radius circle around center
        for seq_idx in range(2, 14):
            item = self.pix.eeprom_items[seq_idx]
            self.assertEqual(int(item.command), 16)
            self.assertEqual(int(item.frame), 6)
            self.assertAlmostEqual(float(item.z), 7.0, places=3)
            dlat_m = (float(item.x) / 1e7 - 17.4450) * 111320.0
            dlon_m = (float(item.y) / 1e7 - 78.3489) * 111320.0 * math.cos(math.radians(17.4450))
            radial_m = math.hypot(dlat_m, dlon_m)
            self.assertAlmostEqual(radial_m, 8.0, delta=0.35)
        self.assertEqual(int(self.pix.eeprom_items[14].command), 20)
        self.assertEqual(int(self.pix.eeprom_items[14].frame), 6)

        self.pix.event_log.clear()
        self.pix.climb_rate_mps = 30.0

        ex_code, ex_body = self._http_post(
            "/api/mission/execute", {"upload_id": ver["upload_id"]}
        )
        self.assertEqual(ex_code, 200, ex_body)
        self.assertEqual(ex_body["status"], "PENDING")

        done = self._poll_command_done(ex_body["cmd_id"], timeout_s=10.0)
        self.assertEqual(done["status"], "COMPLETED", done)

        trace = self._extract_flight_trace(self.pix.event_log)
        self.assertEqual(trace, ["GUIDED", "ARM", "TAKEOFF", "SET_CURRENT_2", "AUTO"])
        self.assertEqual(self.pix.custom_mode, 3)
        self.assertTrue(self.pix.armed)
        self.assertGreaterEqual(self.pix.rel_alt, 6.0)

        # Confirm Cloud Telemetry reflects AUTO mode + climbed altitude
        deadline = time.time() + 3.0
        while time.time() < deadline:
            _, tel = self._http_get("/api/telemetry")
            data = tel.get("data", {})
            if (
                data.get("armed") is True
                and data.get("mode") == "AUTO"
                and float(data.get("altitude_m", 0.0) or 0.0) >= 6.0
            ):
                break
            time.sleep(0.05)
        self.assertEqual(tel["data"]["mode"], "AUTO", tel)
        self.assertTrue(tel["data"]["armed"], tel)
        self.assertGreaterEqual(float(tel["data"]["altitude_m"]), 6.0)

    def test_02_rectangle_and_custom_waypoints_end_to_end(self) -> None:
        self._wait_for_link_alive()
        self.pix.climb_rate_mps = 35.0

        # Part A: Rectangle (4 vertices inside 45m effective geofence -> HOME, TAKEOFF, 4x WP16, RTL = 7 items)
        rect_pts = [
            {"lat": 17.44495, "lon": 78.34885},
            {"lat": 17.44510, "lon": 78.34885},
            {"lat": 17.44510, "lon": 78.34900},
            {"lat": 17.44495, "lon": 78.34900},
        ]
        ver_rect = self._upload_and_wait_verified(
            {
                "mission_type": "rectangle",
                "points": rect_pts,
                "altitude_m": 9.0,
            }
        )
        self.assertEqual(ver_rect["verified_count"], 7)
        self.assertEqual(int(self.pix.eeprom_items[1].command), 22)
        self.assertAlmostEqual(float(self.pix.eeprom_items[1].z), 9.0, places=3)
        for seq_idx in range(2, 6):
            self.assertEqual(int(self.pix.eeprom_items[seq_idx].command), 16)
            self.assertEqual(int(self.pix.eeprom_items[seq_idx].frame), 6)
            self.assertAlmostEqual(float(self.pix.eeprom_items[seq_idx].z), 9.0, places=3)
        self.assertEqual(int(self.pix.eeprom_items[6].command), 20)

        self.pix.event_log.clear()
        ex_code, ex_body = self._http_post(
            "/api/mission/execute", {"upload_id": ver_rect["upload_id"]}
        )
        self.assertEqual(ex_code, 200, ex_body)
        done_rect = self._poll_command_done(ex_body["cmd_id"], timeout_s=10.0)
        self.assertEqual(done_rect["status"], "COMPLETED", done_rect)
        self.assertEqual(
            self._extract_flight_trace(self.pix.event_log),
            ["GUIDED", "ARM", "TAKEOFF", "SET_CURRENT_2", "AUTO"],
        )
        self.assertGreaterEqual(self.pix.rel_alt, 8.0)

        # Simulate landing & disarming between flights
        self.pix.armed = False
        self.pix.rel_alt = 0.0
        self.pix.custom_mode = 4
        deadline = time.time() + 3.0
        while time.time() < deadline:
            telem = self.pi_mux.get_telemetry()
            if not telem.get("armed") and float(telem.get("altitude_m", 99.0)) < 0.2:
                break
            time.sleep(0.05)

        # Part B: Custom Waypoints (3 points -> HOME, TAKEOFF, 3x WP16, RTL = 6 items)
        wp_pts = [
            {"lat": 17.4451, "lon": 78.34895},
            {"lat": 17.44525, "lon": 78.34905},
            {"lat": 17.44515, "lon": 78.34915},
        ]
        ver_wp = self._upload_and_wait_verified(
            {
                "mission_type": "waypoints",
                "points": wp_pts,
                "altitude_m": 6.5,
            }
        )
        self.assertEqual(ver_wp["verified_count"], 6)
        self.assertEqual(int(self.pix.eeprom_items[1].command), 22)
        self.assertAlmostEqual(float(self.pix.eeprom_items[1].z), 6.5, places=3)
        for seq_idx in range(2, 5):
            self.assertEqual(int(self.pix.eeprom_items[seq_idx].command), 16)
            self.assertAlmostEqual(float(self.pix.eeprom_items[seq_idx].z), 6.5, places=3)
        self.assertEqual(int(self.pix.eeprom_items[5].command), 20)

        self.pix.event_log.clear()
        ex2_code, ex2_body = self._http_post(
            "/api/mission/execute", {"upload_id": ver_wp["upload_id"]}
        )
        self.assertEqual(ex2_code, 200, ex2_body)
        done_wp = self._poll_command_done(ex2_body["cmd_id"], timeout_s=10.0)
        self.assertEqual(done_wp["status"], "COMPLETED", done_wp)
        self.assertEqual(
            self._extract_flight_trace(self.pix.event_log),
            ["GUIDED", "ARM", "TAKEOFF", "SET_CURRENT_2", "AUTO"],
        )

    def test_03_safety_gates_409_unverified_and_503_stale_telemetry(self) -> None:
        self._wait_for_link_alive()

        # Gate 1: No mission uploaded yet -> 409 Conflict
        c1, b1 = self._http_post("/api/mission/execute", {})
        self.assertEqual(c1, 409, b1)

        # Gate 2: EEPROM count mismatch -> status FAILED -> 409 Conflict
        self.pix.override_readback_count = 2
        c_up, b_up = self._http_post(
            "/api/mission/upload",
            {
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "altitude_m": 7.0,
                "laps": 1,
            },
        )
        self.assertEqual(c_up, 200, b_up)
        fail_id = b_up["upload_id"]
        deadline = time.time() + 6.0
        fail_rec: Dict[str, Any] = {}
        while time.time() < deadline:
            _, fail_rec = self._http_get(f"/api/mission/upload-status/{fail_id}")
            if fail_rec.get("status") == "FAILED":
                break
            time.sleep(0.05)
        self.assertEqual(fail_rec.get("status"), "FAILED", fail_rec)
        self.assertEqual(fail_rec.get("verified_count"), 2)

        c2, b2 = self._http_post("/api/mission/execute", {"upload_id": fail_id})
        self.assertEqual(c2, 409, b2)

        # Gate 3: QUEUED (not yet VERIFIED) -> 409 Conflict
        self.pix.override_readback_count = None
        self.sync_svc.stop()
        c_up2, b_up2 = self._http_post(
            "/api/mission/upload",
            {
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "altitude_m": 7.0,
                "laps": 1,
            },
        )
        self.assertEqual(c_up2, 200, b_up2)
        c3, b3 = self._http_post("/api/mission/execute", {"upload_id": b_up2["upload_id"]})
        self.assertEqual(c3, 409, b3)

        # Gate 4: Pi link drops > 5.0s -> 503 Service Unavailable
        stale_deadline = time.time() + 7.0
        tel_body: Dict[str, Any] = {}
        while time.time() < stale_deadline:
            _, tel_body = self._http_get("/api/telemetry")
            if tel_body.get("link_alive") is False:
                break
            time.sleep(0.2)
        self.assertFalse(tel_body.get("link_alive"), tel_body)
        self.assertGreater(float(tel_body.get("telemetry_age_sec") or 0.0), 5.0)

        c4, b4 = self._http_post("/api/mission/execute", {"upload_id": b_up2["upload_id"]})
        self.assertEqual(c4, 503, b4)
        self.assertFalse(b4.get("link_alive"))

    def test_04_prearm_rejection_surfaces_statustext_end_to_end(self) -> None:
        self._wait_for_link_alive()
        ver = self._upload_and_wait_verified(
            {
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "altitude_m": 7.0,
                "laps": 1,
            }
        )

        self.pix.event_log.clear()
        self.pix.deny_arm_statustext = "Arm: Pitch/Roll is not neutral"

        ex_code, ex_body = self._http_post(
            "/api/mission/execute", {"upload_id": ver["upload_id"]}
        )
        self.assertEqual(ex_code, 200, ex_body)

        done = self._poll_command_done(ex_body["cmd_id"], timeout_s=10.0)
        self.assertEqual(done["status"], "FAILED", done)
        self.assertIn("Arm: Pitch/Roll is not neutral", done.get("error_message") or "")

        # Verify TAKEOFF (22) and AUTO (mode 3) were NEVER sent
        cmds = [e["command"] for e in self.pix.event_log if e["type"] == "COMMAND_LONG"]
        self.assertNotIn(22, cmds)
        auto_cmds = [
            e for e in self.pix.event_log
            if e["type"] == "COMMAND_LONG" and e["command"] == 176 and int(round(e["p2"])) == 3
        ]
        self.assertEqual(auto_cmds, [])

        # Confirm STATUSTEXT reaches browser-facing GET /api/telemetry
        deadline = time.time() + 3.0
        found_in_telem = False
        last_tel: Dict[str, Any] = {}
        while time.time() < deadline:
            _, last_tel = self._http_get("/api/telemetry")
            d = last_tel.get("data", {})
            joined = " | ".join(
                [str(d.get("last_statustext", ""))]
                + [str(x) for x in (d.get("statustext_history") or [])]
            )
            if "Arm: Pitch/Roll is not neutral" in joined:
                found_in_telem = True
                break
            time.sleep(0.05)
        self.assertTrue(found_in_telem, last_tel)

    def test_05_mid_climb_cloud_rtl_preemption(self) -> None:
        self._wait_for_link_alive()
        ver = self._upload_and_wait_verified(
            {
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "altitude_m": 7.0,
                "laps": 1,
            }
        )

        self.pix.event_log.clear()
        self.pix.freeze_climb_at_m = 3.0
        self.pix.climb_rate_mps = 35.0

        ex_code, ex_body = self._http_post(
            "/api/mission/execute", {"upload_id": ver["upload_id"]}
        )
        self.assertEqual(ex_code, 200, ex_body)
        exec_cmd_id = ex_body["cmd_id"]

        # Wait until drone is airborne & hovering below target altitude
        deadline = time.time() + 5.0
        while time.time() < deadline:
            _, tel = self._http_get("/api/telemetry")
            d = tel.get("data", {})
            if d.get("armed") is True and float(d.get("altitude_m", 0.0) or 0.0) >= 2.2:
                break
            time.sleep(0.05)

        # Operator triggers priority-1 Cloud RTL mid-climb
        rtl_code, rtl_body = self._http_post("/api/command/rtl", {})
        self.assertEqual(rtl_code, 200, rtl_body)
        self.assertEqual(rtl_body["priority"], 1)

        rtl_done = self._poll_command_done(rtl_body["cmd_id"], timeout_s=6.0)
        self.assertEqual(rtl_done["status"], "COMPLETED", rtl_done)

        exec_done = self._poll_command_done(exec_cmd_id, timeout_s=6.0)
        self.assertEqual(exec_done["status"], "FAILED", exec_done)

        self.assertEqual(self.pix.custom_mode, 6)  # RTL
        set_cur = [e for e in self.pix.event_log if e["type"] == "MISSION_SET_CURRENT"]
        self.assertEqual(set_cur, [], "Must NEVER advance to SET_CURRENT after RTL preempt")
        auto_cmds = [
            e for e in self.pix.event_log
            if e["type"] == "COMMAND_LONG" and e["command"] == 176 and int(round(e["p2"])) == 3
        ]
        self.assertEqual(auto_cmds, [], "Must NEVER enter AUTO after RTL preempt")

        deadline = time.time() + 3.0
        while time.time() < deadline:
            _, tel = self._http_get("/api/telemetry")
            if tel.get("data", {}).get("mode") == "RTL":
                break
            time.sleep(0.05)
        self.assertEqual(tel["data"]["mode"], "RTL", tel)

    def test_06_mid_climb_pilot_rc_override(self) -> None:
        self._wait_for_link_alive()
        ver = self._upload_and_wait_verified(
            {
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "altitude_m": 7.0,
                "laps": 1,
            }
        )

        self.pix.event_log.clear()
        self.pix.freeze_climb_at_m = 3.0
        self.pix.climb_rate_mps = 35.0
        self.pix.rc_override_mode_after_s = 0.35
        self.pix.rc_override_target_mode = 5  # LOITER

        ex_code, ex_body = self._http_post(
            "/api/mission/execute", {"upload_id": ver["upload_id"]}
        )
        self.assertEqual(ex_code, 200, ex_body)

        exec_done = self._poll_command_done(ex_body["cmd_id"], timeout_s=8.0)
        self.assertEqual(exec_done["status"], "FAILED", exec_done)
        self.assertIn("LOITER", exec_done.get("error_message") or "")

        # Pi must respect pilot LOITER and never push AUTO or SET_CURRENT
        self.assertEqual(self.pix.custom_mode, 5)
        set_cur = [e for e in self.pix.event_log if e["type"] == "MISSION_SET_CURRENT"]
        self.assertEqual(set_cur, [])
        auto_cmds = [
            e for e in self.pix.event_log
            if e["type"] == "COMMAND_LONG" and e["command"] == 176 and int(round(e["p2"])) == 3
        ]
        self.assertEqual(auto_cmds, [])

        deadline = time.time() + 3.0
        while time.time() < deadline:
            _, tel = self._http_get("/api/telemetry")
            if tel.get("data", {}).get("mode") == "LOITER":
                break
            time.sleep(0.05)
        self.assertEqual(tel["data"]["mode"], "LOITER", tel)


if __name__ == "__main__":
    unittest.main()
