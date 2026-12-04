"""
Validation & Multi-Process Concurrency Stress Tests for SKYCON Cloud Relay (Step 1).
Covers SQLite WAL queue atomicity, expiry/timeout rules, safety priority=1 ordering,
shape normalization (circle/rectangle/waypoints/explicit ArduPilot), strict EEPROM
count verification guard, and /api/mission/execute pre-flight gates.
"""

from __future__ import annotations

import copy
import multiprocessing
import os
import re
import sqlite3
import sys
import tempfile
import time
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.cloud_db import CloudDatabase, cloud_db
from backend.main import app as flask_app
from backend.mavlink_multiplexer import mavlink_mux
from backend.mission_engine import mission_engine


def _mp_upload_worker(db_path: str, worker_idx: int, count: int, out_queue: multiprocessing.Queue) -> None:
    """Spawn-safe top-level worker simulating concurrent WSGI workers handling uploads."""
    os.environ["SKYCON_CLOUD_DB_PATH"] = db_path
    cloud_db.reset_db_path(db_path)
    mavlink_mux.is_connected = False
    mavlink_mux.is_simulation = False
    mission_engine.geofence_manually_configured = False

    client = flask_app.test_client()
    errors = []
    uploaded_cmd_ids = []
    for i in range(count):
        res = client.post(
            "/api/mission/upload",
            json={
                "mission_type": "circle",
                "center": {"lat": 17.4450 + worker_idx * 0.0001, "lon": 78.3489},
                "radius_m": 10.0,
                "laps": 1,
                "altitude_m": 8.0 + (i % 4),
                "speed_ms": 3.0,
                "direction": "CW",
            },
        )
        if res.status_code != 200:
            errors.append(f"worker {worker_idx} item {i}: status={res.status_code} body={res.get_data(as_text=True)}")
        else:
            data = res.get_json()
            uploaded_cmd_ids.append(data["cmd_id"])
    out_queue.put({"uploaded": uploaded_cmd_ids, "errors": errors})


def _mp_claim_worker(db_path: str, worker_idx: int, duration_s: float, out_queue: multiprocessing.Queue) -> None:
    """Spawn-safe top-level worker simulating concurrent Pi/WSGI telemetry claim calls."""
    os.environ["SKYCON_CLOUD_DB_PATH"] = db_path
    cloud_db.reset_db_path(db_path)
    mavlink_mux.is_connected = False
    mavlink_mux.is_simulation = False

    client = flask_app.test_client()
    claimed_cmd_ids = []
    errors = []
    deadline = time.time() + duration_s
    while time.time() < deadline:
        res = client.post(
            "/api/sync/telemetry",
            json={
                "source": f"PI_CLAIM_WORKER_{worker_idx}",
                "telemetry": {
                    "connected": True,
                    "lat": 17.4450,
                    "lon": 78.3489,
                    "gps_fix_type": 3,
                    "flight_mode": "LOITER",
                },
            },
        )
        if res.status_code != 200:
            errors.append(f"claim worker {worker_idx}: status={res.status_code}")
        else:
            cmds = res.get_json().get("pending_commands", [])
            for c in cmds:
                claimed_cmd_ids.append(c["cmd_id"])
        time.sleep(0.01)
    out_queue.put({"claimed": claimed_cmd_ids, "errors": errors})


class TestCloudRelayQueue(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self._db_path = os.path.join(self._tmpdir.name, "test_skycon_cloud.db")
        self._prev_env = os.environ.get("SKYCON_CLOUD_DB_PATH")
        os.environ["SKYCON_CLOUD_DB_PATH"] = self._db_path
        cloud_db.reset_db_path(self._db_path)

        self._prev_conn = mavlink_mux.is_connected
        self._prev_sim = mavlink_mux.is_simulation
        mavlink_mux.is_connected = False
        mavlink_mux.is_simulation = False

        # Snapshot and reset mission engine geofence to Chennai placeholder
        self._prev_manual_gf = mission_engine.geofence_manually_configured
        self._prev_home = copy.deepcopy(mission_engine.home_location)
        self._prev_geofence = copy.deepcopy(mission_engine.geofence)
        self._prev_spatial_grid = copy.deepcopy(mission_engine.spatial_grid)

        mission_engine.geofence_manually_configured = False
        mission_engine.home_location = {"lat": 13.0827, "lon": 80.2707, "alt": 0.0}
        mission_engine.geofence = {
            "enabled": True,
            "type": "CIRCLE",
            "radius": 150.0,
            "alt_max": 25.0,
            "braking_buffer_m": 3.0,
            "center": {"lat": 13.0827, "lon": 80.2707},
        }
        self.client = flask_app.test_client()

    def tearDown(self) -> None:
        mavlink_mux.is_connected = self._prev_conn
        mavlink_mux.is_simulation = self._prev_sim
        mission_engine.geofence_manually_configured = self._prev_manual_gf
        mission_engine.home_location = self._prev_home
        mission_engine.geofence = self._prev_geofence
        mission_engine.spatial_grid = self._prev_spatial_grid
        if self._prev_env is None:
            os.environ.pop("SKYCON_CLOUD_DB_PATH", None)
        else:
            os.environ["SKYCON_CLOUD_DB_PATH"] = self._prev_env
        cloud_db.reset_db_path(None)
        self._tmpdir.cleanup()

    def test_01_sqlite_wal_pragmas_and_schema(self) -> None:
        conn = sqlite3.connect(self._db_path)
        try:
            jm = conn.execute("PRAGMA journal_mode;").fetchone()[0]
            self.assertEqual(str(jm).lower(), "wal")
            tables = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table';"
                ).fetchall()
            }
            self.assertTrue({"commands", "mission_uploads", "telemetry_state"}.issubset(tables))
        finally:
            conn.close()

        with cloud_db._read_conn() as c2:
            self.assertEqual(c2.execute("PRAGMA busy_timeout;").fetchone()[0], 5000)
            self.assertEqual(c2.execute("PRAGMA foreign_keys;").fetchone()[0], 1)

    def test_02_shape_and_explicit_mission_normalization(self) -> None:
        # 1. Circle mission
        res = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 12.0,
                "laps": 2,
                "altitude_m": 8.5,
                "speed_ms": 3.2,
                "direction": "CCW",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertRegex(data["upload_id"], r"^UPL_\d+_[0-9a-f]{6}$")
        self.assertRegex(data["cmd_id"], r"^CMD_\d+_[0-9a-f]{6}$")
        self.assertEqual(data["status"], "QUEUED")
        # 2 (Home+Takeoff) + 2*12 (Circle) + 1 (RTL) = 27
        self.assertEqual(data["expected_count"], 27)
        self.assertEqual(data["first_wp_seq"], 2)

        # Claim and inspect exact ArduPilot table
        sync_res = self.client.post(
            "/api/sync/telemetry",
            json={"telemetry": {"connected": True, "lat": 17.4450, "lon": 78.3489, "gps_fix_type": 3}},
        )
        cmds = sync_res.get_json()["pending_commands"]
        self.assertEqual(len(cmds), 1)
        items = cmds[0]["payload"]["items"]
        self.assertEqual(items[0]["seq"], 0)
        self.assertEqual(items[0]["alt"], 0.0)
        self.assertEqual(items[1]["seq"], 1)
        self.assertEqual(items[1]["command"], 22)
        self.assertEqual(items[1]["alt"], 8.5)
        self.assertGreater(abs(items[1]["lat"]), 0.001)
        self.assertEqual(items[-1]["command"], 20)
        self.assertEqual(items[-1]["alt"], 0.0)

        # 2. Rectangle mission
        rect_res = self.client.post(
            "/api/mission/upload-to-pixhawk",
            json={
                "mission_type": "rectangle",
                "points": [
                    {"lat": 17.4450, "lon": 78.3489},
                    {"lat": 17.4452, "lon": 78.3489},
                    {"lat": 17.4452, "lon": 78.3492},
                    {"lat": 17.4450, "lon": 78.3492},
                ],
                "altitude_m": 10.0,
                "speed_ms": 4.0,
            },
        )
        self.assertEqual(rect_res.status_code, 200)
        self.assertEqual(rect_res.get_json()["expected_count"], 7)

        # 3. Explicit ArduPilot array preserving Seq 0 sentinel + RTL sentinel
        explicit_res = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "custom",
                "items": [
                    {"seq": 0, "command": 16, "lat": 0.0, "lon": 0.0, "alt": 0.0, "action": "HOME"},
                    {"seq": 1, "command": 22, "lat": 17.4450, "lon": 78.3489, "alt": 9.0, "action": "TAKEOFF"},
                    {"seq": 2, "command": 16, "lat": 17.4451, "lon": 78.3490, "alt": 9.0, "action": "WAYPOINT"},
                    {"seq": 3, "command": 20, "lat": 0.0, "lon": 0.0, "alt": 0.0, "action": "RTL"},
                ],
            },
        )
        self.assertEqual(explicit_res.status_code, 200)
        self.assertEqual(explicit_res.get_json()["expected_count"], 4)

    def test_03_altitude_bounds_and_sentinel_rejections(self) -> None:
        # Altitude below 2.0m rejected
        bad_alt = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 10.0,
                "laps": 1,
                "altitude_m": 1.5,
            },
        )
        self.assertEqual(bad_alt.status_code, 400)

        # Altitude above geofence max (25m) rejected
        high_alt = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "waypoints",
                "points": [{"lat": 17.4450, "lon": 78.3489}],
                "altitude_m": 30.0,
            },
        )
        self.assertEqual(high_alt.status_code, 400)

        # (0, 0) coordinate rejected on nav waypoint
        zero_nav = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "custom",
                "items": [
                    {"seq": 0, "command": 16, "lat": 0.0, "lon": 0.0, "alt": 0.0, "action": "HOME"},
                    {"seq": 1, "command": 22, "lat": 17.4450, "lon": 78.3489, "alt": 8.0, "action": "TAKEOFF"},
                    {"seq": 2, "command": 16, "lat": 0.0, "lon": 0.0, "alt": 8.0, "action": "WAYPOINT"},
                    {"seq": 3, "command": 20, "lat": 0.0, "lon": 0.0, "alt": 0.0, "action": "RTL"},
                ],
            },
        )
        self.assertEqual(zero_nav.status_code, 400)

    def test_04_gps_fix_type_geofence_anchoring(self) -> None:
        # fix_type < 3 must NOT overwrite Chennai placeholder
        self.client.post(
            "/api/sync/telemetry",
            json={"telemetry": {"connected": True, "lat": 17.4450, "lon": 78.3489, "gps_fix_type": 2}},
        )
        self.assertAlmostEqual(mission_engine.geofence["center"]["lat"], 13.0827, places=3)

        # fix_type >= 3 MUST anchor placeholder geofence
        self.client.post(
            "/api/sync/telemetry",
            json={"telemetry": {"connected": True, "lat": 17.4450, "lon": 78.3489, "gps_fix_type": 3}},
        )
        self.assertAlmostEqual(mission_engine.geofence["center"]["lat"], 17.4450, places=3)
        self.assertAlmostEqual(mission_engine.geofence["center"]["lon"], 78.3489, places=3)

    def test_05_verification_guard_and_execute_gates(self) -> None:
        # 503 when telemetry missing
        exec_no_tel = self.client.post("/api/mission/execute", json={})
        self.assertEqual(exec_no_tel.status_code, 503)

        # Upload circle mission
        up_res = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 10.0,
                "laps": 1,
                "altitude_m": 7.0,
            },
        )
        upload_id = up_res.get_json()["upload_id"]
        expected_count = up_res.get_json()["expected_count"]

        # Send stale telemetry (> 5.0s old) -> execute must still reject 503
        cloud_db.save_telemetry({"telemetry": {"connected": True}}, updated_at=time.time() - 8.0)
        exec_stale = self.client.post("/api/mission/execute", json={"upload_id": upload_id})
        self.assertEqual(exec_stale.status_code, 503)

        # Send fresh telemetry via API -> execute must reject 409 because upload is QUEUED/CLAIMED
        self.client.post(
            "/api/sync/telemetry",
            json={"telemetry": {"connected": True, "lat": 17.4450, "lon": 78.3489, "gps_fix_type": 3}},
        )
        exec_unverified = self.client.post("/api/mission/execute", json={"upload_id": upload_id})
        self.assertEqual(exec_unverified.status_code, 409)

        # EEPROM count mismatch forces FAILED and keeps execute rejected (409)
        mismatch_res = self.client.post(
            "/api/sync/mission-status",
            json={"upload_id": upload_id, "status": "VERIFIED", "verified_count": expected_count - 1},
        )
        self.assertEqual(mismatch_res.status_code, 200)
        st_bad = self.client.get(f"/api/mission/upload-status/{upload_id}").get_json()
        self.assertEqual(st_bad["status"], "FAILED")
        self.assertFalse(st_bad["verified"])
        self.assertIn("EEPROM count mismatch", st_bad["error_message"])
        self.assertEqual(self.client.post("/api/mission/execute", json={"upload_id": upload_id}).status_code, 409)

        # New upload + exact count verification -> execute succeeds (200)
        up2 = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "circle",
                "center": {"lat": 17.4450, "lon": 78.3489},
                "radius_m": 8.0,
                "laps": 1,
                "altitude_m": 7.0,
            },
        ).get_json()
        uid2 = up2["upload_id"]
        cnt2 = up2["expected_count"]
        self.client.post(
            "/api/sync/mission-status",
            json={"upload_id": uid2, "status": "UPLOADING", "verified_count": 2},
        )
        self.assertEqual(self.client.post("/api/mission/execute", json={"upload_id": uid2}).status_code, 409)

        self.client.post(
            "/api/sync/mission-status",
            json={"upload_id": uid2, "status": "VERIFIED", "verified_count": cnt2},
        )
        st_ok = self.client.get(f"/api/mission/upload-status/{uid2}").get_json()
        self.assertEqual(st_ok["status"], "VERIFIED")
        self.assertTrue(st_ok["verified"])

        # /api/telemetry exposes link_alive, telemetry_age_sec, latest_upload
        tel_res = self.client.get("/api/telemetry").get_json()
        self.assertTrue(tel_res["link_alive"])
        self.assertLessEqual(tel_res["telemetry_age_sec"], 5.0)
        self.assertEqual(tel_res["latest_upload"]["upload_id"], uid2)

        exec_ok = self.client.post("/api/mission/execute", json={"upload_id": uid2})
        self.assertEqual(exec_ok.status_code, 200)
        exec_json = exec_ok.get_json()
        self.assertTrue(exec_json["ok"])
        self.assertEqual(exec_json["status"], "PENDING")
        self.assertRegex(exec_json["cmd_id"], r"^CMD_\d+_[0-9a-f]{6}$")

        # /api/mission/clear invalidates verified upload and queues CLEAR_MISSION
        clr_res = self.client.post("/api/mission/clear").get_json()
        self.assertTrue(clr_res["ok"])
        self.assertEqual(self.client.post("/api/mission/execute", json={"upload_id": uid2}).status_code, 409)

    def test_06_expiry_timeout_and_no_retry(self) -> None:
        db = CloudDatabase(self._db_path)
        t0 = 1_700_000_000.0

        # Stale pending commands past TTLs
        exec_old = db.queue_command("EXECUTE_MISSION", {"upload_id": "UPL_1"}, created_at=t0 - 16.0)
        rtl_old = db.queue_command("RTL", {}, created_at=t0 - 21.0)
        up_old = db.create_mission_upload_and_command(
            "circle",
            [
                {"seq": 0, "command": 16, "lat": 0, "lon": 0, "alt": 0},
                {"seq": 1, "command": 22, "lat": 17.4, "lon": 78.3, "alt": 7},
                {"seq": 2, "command": 16, "lat": 17.4001, "lon": 78.3001, "alt": 7},
            ],
            takeoff_alt=7.0,
            created_at=t0 - 31.0,
        )

        # Fresh command
        fresh_rtl = db.queue_command("RTL", {}, created_at=t0 - 2.0)

        claimed = db.claim_pending_commands(now=t0)
        self.assertEqual([c["cmd_id"] for c in claimed], [fresh_rtl["cmd_id"]])

        self.assertEqual(db.get_command_status(exec_old["cmd_id"])["status"], "EXPIRED")
        self.assertEqual(db.get_command_status(rtl_old["cmd_id"])["status"], "EXPIRED")
        self.assertEqual(db.get_command_status(up_old["cmd_id"])["status"], "EXPIRED")
        self.assertEqual(db.get_mission_upload_status(up_old["upload_id"])["status"], "FAILED")

        # Test CLAIMED timeout (UPLOAD > 45s -> FAILED upload & cmd; OTHER > 20s -> FAILED without re-queue)
        up2 = db.create_mission_upload_and_command(
            "waypoints",
            [
                {"seq": 0, "command": 16, "lat": 0, "lon": 0, "alt": 0},
                {"seq": 1, "command": 22, "lat": 17.4, "lon": 78.3, "alt": 7},
                {"seq": 2, "command": 16, "lat": 17.4001, "lon": 78.3001, "alt": 7},
            ],
            takeoff_alt=7.0,
            created_at=t0 + 1.0,
        )
        exec2 = db.queue_command("EXECUTE_MISSION", {"upload_id": up2["upload_id"]}, created_at=t0 + 2.0)
        db.claim_pending_commands(now=t0 + 3.0)

        # At t0 + 25s (22s after claim): fresh_rtl and exec2 (>20s) fail, upload (<45s) stays CLAIMED
        db.claim_pending_commands(now=t0 + 25.0)
        self.assertEqual(db.get_command_status(exec2["cmd_id"])["status"], "FAILED")
        self.assertEqual(db.get_command_status(fresh_rtl["cmd_id"])["status"], "FAILED")
        self.assertEqual(db.get_command_status(up2["cmd_id"])["status"], "CLAIMED")

        # At t0 + 50s (47s after claim): upload command & upload record fail
        claimed_later = db.claim_pending_commands(now=t0 + 50.0)
        self.assertEqual(claimed_later, [])
        self.assertEqual(db.get_command_status(up2["cmd_id"])["status"], "FAILED")
        self.assertEqual(db.get_mission_upload_status(up2["upload_id"])["status"], "FAILED")

    def test_07_safety_priority_1_ordering(self) -> None:
        # Queue mission command (priority 10) first
        up = self.client.post(
            "/api/mission/upload",
            json={
                "mission_type": "waypoints",
                "points": [{"lat": 17.4450, "lon": 78.3489}],
                "altitude_m": 8.0,
            },
        ).get_json()
        clr = self.client.post("/api/mission/clear").get_json()

        # Queue safety commands (priority 1) afterward — works even with unverified upload
        rtl = self.client.post("/api/command/rtl").get_json()
        land = self.client.post("/api/command/land").get_json()
        disarm = self.client.post("/api/command/disarm").get_json()
        mode = self.client.post("/api/command/set-mode", json={"mode": "LOITER"}).get_json()

        sync_res = self.client.post("/api/sync/telemetry", json={"telemetry": {"connected": True}}).get_json()
        claimed = sync_res["pending_commands"]
        claimed_ids = [c["cmd_id"] for c in claimed]
        self.assertEqual(
            claimed_ids,
            [rtl["cmd_id"], land["cmd_id"], disarm["cmd_id"], mode["cmd_id"], up["cmd_id"], clr["cmd_id"]],
        )
        self.assertEqual([c["priority"] for c in claimed], [1, 1, 1, 1, 10, 10])

        # Command result callback and status endpoint
        res_cb = self.client.post(
            "/api/sync/command-result",
            json={"cmd_id": rtl["cmd_id"], "status": "COMPLETED", "result": {"mode": "RTL"}},
        )
        self.assertEqual(res_cb.status_code, 200)
        cmd_st = self.client.get(f"/api/command/status/{rtl['cmd_id']}").get_json()
        self.assertEqual(cmd_st["status"], "COMPLETED")

    def test_08_multiprocess_concurrent_stress(self) -> None:
        ctx = multiprocessing.get_context("spawn")
        q = ctx.Queue()

        uploaders = [
            ctx.Process(target=_mp_upload_worker, args=(self._db_path, idx, 8, q))
            for idx in range(3)
        ]
        claimers = [
            ctx.Process(target=_mp_claim_worker, args=(self._db_path, idx, 2.0, q))
            for idx in range(2)
        ]

        for p in uploaders + claimers:
            p.start()
        for p in uploaders + claimers:
            p.join(timeout=30.0)
            self.assertEqual(p.exitcode, 0)

        results = [q.get(timeout=5.0) for _ in range(len(uploaders) + len(claimers))]
        uploaded_ids = []
        claimed_ids = []
        errors = []
        for item in results:
            errors.extend(item.get("errors", []))
            uploaded_ids.extend(item.get("uploaded", []))
            claimed_ids.extend(item.get("claimed", []))

        self.assertEqual(errors, [])
        self.assertEqual(len(uploaded_ids), 24)

        # Drain any trailing commands uploaded right before claimers exited
        trailing = cloud_db.claim_pending_commands()
        claimed_ids.extend(c["cmd_id"] for c in trailing)

        # Assert zero duplicates and zero dropped commands across processes
        self.assertEqual(len(claimed_ids), len(set(claimed_ids)))
        self.assertEqual(set(claimed_ids), set(uploaded_ids))


if __name__ == "__main__":
    unittest.main(verbosity=2)
