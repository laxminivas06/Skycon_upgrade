"""
=====================================================================================
SKYCON SYSTEM VALIDATION SUITE — PHASE 7
TEST MODULE: test_mission_upload.py
MAVLink v2 Binary Mission Transfer Protocol, Coordinate Frames & Route Integrity
=====================================================================================
"""

import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.mavlink_multiplexer import mavlink_mux
from backend.route_validator import route_validator


class TestMissionUploadValidation(unittest.TestCase):
    """Validates standard MAVLink v2 binary mission protocol, frames, and rejection of invalid items."""

    def setUp(self):
        self.mux = mavlink_mux

    def test_01_mission_item_int_upload_protocol(self):
        """Verify mission upload using standard ArduPilot MISSION_ITEM_INT protocol."""
        valid_waypoints = [
            {"lat": 13.0827, "lon": 80.2707, "alt": 10.0, "speed": 3.0},
            {"lat": 13.0828, "lon": 80.2708, "alt": 10.0, "speed": 3.0},
            {"lat": 13.0829, "lon": 80.2707, "alt": 10.0, "speed": 3.0}
        ]
        ok, msg, ack = self.mux.upload_mission(valid_waypoints)
        self.assertTrue(ok, f"Upload failed: {msg}")
        self.assertEqual(self.mux.telemetry["mission_items_count"], len(valid_waypoints))

    def test_02_null_island_waypoint_rejection(self):
        """Verify coordinates at (0, 0) are strictly rejected before upload."""
        null_waypoints = [
            {"lat": 0.0, "lon": 0.0, "alt": 10.0}
        ]
        validation = route_validator.validate_plan(
            null_waypoints,
            {"type": "CIRCLE", "radius": 50.0, "alt_max": 25.0},
            {"lat": 13.0827, "lon": 80.2707}
        )
        self.assertFalse(validation.is_valid, "Null Island waypoint was not rejected!")
        self.assertTrue(any(iss.get("rule") == "INVALID_COORDINATES" for iss in validation.issues))

    def test_03_empty_mission_upload_rejection(self):
        """Verify uploading an empty waypoint list is rejected."""
        ok, msg, count = self.mux.upload_mission([])
        self.assertFalse(ok)

    def test_04_mission_clear_all_protocol(self):
        """Verify MAVLink MISSION_CLEAR_ALL frame construction."""
        pkt = self.mux.build_mission_clear_all_packet()
        self.assertGreater(len(pkt), 10)
        self.assertEqual(pkt[0], 0xFD)

    def test_05_seq0_and_zero_coord_rtl_land_allowed(self):
        """Verify Home (alt=0) + Takeoff + Circle WPs + RTL(0,0,0) pass route_validator with geofence enabled."""
        circle_wps = [
            {"seq": 0, "command": 16, "lat": 17.4450, "lon": 78.3489, "alt": 0.0},
            {"seq": 1, "command": 22, "lat": 17.4450, "lon": 78.3489, "alt": 5.0},
            {"seq": 2, "command": 16, "lat": 17.44505, "lon": 78.34895, "alt": 5.0},
            {"seq": 3, "command": 20, "lat": 0.0, "lon": 0.0, "alt": 0.0},
        ]
        geofence = {
            "enabled": True,
            "type": "CIRCLE",
            "center": {"lat": 17.4450, "lon": 78.3489},
            "radius": 50.0,
            "alt_max": 25.0,
            "braking_buffer_m": 5.0
        }
        val = route_validator.validate_plan(circle_wps, geofence, {"lat": 17.4450, "lon": 78.3489})
        self.assertTrue(val.is_valid, f"Circle plan with Seq 0 & RTL rejected: {val.summary} / {val.issues}")

    def test_06_pythonanywhere_cloud_upload_and_commands_relay(self):
        """Verify full PythonAnywhere Cloud Relay -> RPi 4 queue -> status callback upload flow."""
        import tempfile
        from backend.cloud_db import cloud_db
        from backend.main import app as flask_app
        from backend.mission_engine import mission_engine
        from backend.cloud_sync import CloudSyncService
        from backend.simple_json_store import json_store

        orig_conn = self.mux.is_connected
        orig_sim = self.mux.is_simulation
        orig_gf = dict(mission_engine.geofence)
        orig_home = dict(mission_engine.home_location)
        orig_manual_gf = mission_engine.geofence_manually_configured
        orig_db_env = os.environ.get("SKYCON_CLOUD_DB_PATH")
        tmpdir = tempfile.TemporaryDirectory()
        temp_db_path = os.path.join(tmpdir.name, "test_06_cloud.db")

        try:
            os.environ["SKYCON_CLOUD_DB_PATH"] = temp_db_path
            cloud_db.reset_db_path(temp_db_path)

            # Simulate PythonAnywhere cloud WSGI process (no local serial port attached)
            self.mux.is_connected = False
            self.mux.is_simulation = False
            mission_engine.geofence_manually_configured = False
            mission_engine.geofence["center"] = {"lat": 13.0827, "lon": 80.2707}
            client = flask_app.test_client()

            # 1. RPi syncs live telemetry from a non-Chennai field ground (e.g. Hyderabad)
            sync_res = client.post("/api/sync/telemetry", json={
                "source": "SKYCON_COMPANION_PI4",
                "telemetry": {
                    "connected": True,
                    "lat": 17.4450,
                    "lon": 78.3489,
                    "lat_lon_valid": True,
                    "flight_mode": "LOITER",
                    "heartbeat_age_s": 0.2
                }
            })
            self.assertEqual(sync_res.status_code, 200)

            # 2. Browser uploads mission via PythonAnywhere
            up_res = client.post("/api/mission/upload-to-pixhawk", json={
                "upload_id": "up_test_pa_01",
                "waypoints": [
                    {"seq": 0, "command": 16, "frame": 0, "lat": 17.4450, "lon": 78.3489, "alt": 0.0},
                    {"seq": 1, "command": 22, "frame": 6, "lat": 17.4450, "lon": 78.3489, "alt": 5.0},
                    {"seq": 2, "command": 16, "frame": 6, "lat": 17.44504, "lon": 78.34894, "alt": 5.0},
                    {"seq": 3, "command": 20, "frame": 0, "lat": 17.4450, "lon": 78.3489, "alt": 0.0}
                ]
            })
            self.assertEqual(up_res.status_code, 200, up_res.get_data(as_text=True))
            up_data = up_res.get_json()["data"]
            self.assertTrue(up_data["queued"])
            self.assertEqual(up_data["upload_id"], "up_test_pa_01")

            # 3. Also test orbit, reposition, altitude, start-px queueing
            self.assertEqual(client.post("/api/command/orbit", json={"radius": 5, "speed": 2, "lat": 17.4450, "lon": 78.3489, "alt": 5}).status_code, 200)
            self.assertEqual(client.post("/api/command/reposition", json={"lat": 17.44504, "lon": 78.34894, "alt": 5, "speed": 2}).status_code, 200)
            self.assertEqual(client.post("/api/command/altitude", json={"altitude": 6}).status_code, 200)
            self.assertEqual(client.post("/api/mission/start-px", json={}).status_code, 200)

            # 4. RPi sync polls and receives pending commands
            poll_res = client.post("/api/sync/telemetry", json={"source": "SKYCON_COMPANION_PI4", "telemetry": {"connected": True}})
            pending = poll_res.get_json()["data"]["pending_commands"]
            cmd_names = [c["command"] for c in pending]
            self.assertIn("UPLOAD_MISSION", cmd_names)
            self.assertIn("ORBIT", cmd_names)
            self.assertIn("REPOSITION", cmd_names)
            self.assertIn("CHANGE_ALTITUDE", cmd_names)
            self.assertIn("START_MISSION", cmd_names)

            # 5. Execute on CloudSyncService & post upload status back to PythonAnywhere
            sync_svc = CloudSyncService(cloud_url="")
            self.mux.is_simulation = True
            sync_svc._execute_cloud_commands(pending)
            self.assertGreaterEqual(len(sync_svc._upload_results_buffer), 1)
            report = sync_svc._upload_results_buffer[0]
            self.assertTrue(report["success"])

            cb_res = client.post("/api/sync/mission-status", json=report)
            self.assertEqual(cb_res.status_code, 200)

            # 6. Browser polls upload status and gets confirmed success
            st_res = client.get("/api/mission/upload-status/up_test_pa_01")
            self.assertEqual(st_res.status_code, 200)
            st_data = st_res.get_json()["data"]
            self.assertEqual(st_data["status"], "VERIFIED")
            self.assertTrue(st_data["verified"])
            self.assertTrue(st_data["success"])
        finally:
            self.mux.is_connected = orig_conn
            self.mux.is_simulation = orig_sim
            mission_engine.geofence = orig_gf
            mission_engine.home_location = orig_home
            mission_engine.geofence_manually_configured = orig_manual_gf
            if orig_db_env is None:
                os.environ.pop("SKYCON_CLOUD_DB_PATH", None)
            else:
                os.environ["SKYCON_CLOUD_DB_PATH"] = orig_db_env
            cloud_db.reset_db_path(None)
            tmpdir.cleanup()


if __name__ == "__main__":
    unittest.main()
