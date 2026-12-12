"""
Phase 6 Local-First GCS & Air-Gap Tests:
1. NetworkManager airgap_mode skips 8.8.8.8 DNS probes and keeps local AP online
2. frontend/index.html has zero external CDN links
3. FastAPI server.py local upload -> upload-status -> execute -> command-status
   works without PythonAnywhere cloud HTTP 409 dependency
4. Replay & After-Action HTML report generation from Blackbox run folder
"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.blackbox import BlackboxLogger
from backend.network_manager import NetworkManager, NetworkState
from backend.run_report import list_runs, load_run, render_after_action_html


class TestPhase6LocalGcs(unittest.TestCase):
    def test_network_manager_airgap_skips_dns_probe(self) -> None:
        nm = NetworkManager()
        nm.airgap_mode = True
        with patch.object(nm, "_check_wifi_interface", return_value=(True, "SKYCON-AP", -42, "10.42.0.1")), \
             patch.object(nm, "_check_internet_socket", side_effect=AssertionError("Must not probe 8.8.8.8 in airgap")):
            st = nm.probe_network()
            self.assertEqual(st, NetworkState.ONLINE)
            self.assertFalse(nm.internet_accessible)

    def test_frontend_index_has_no_external_cdns(self) -> None:
        html_text = Path("frontend/index.html").read_text(encoding="utf-8")
        self.assertNotIn("fonts.googleapis.com", html_text)
        self.assertNotIn("unpkg.com", html_text)
        self.assertNotIn("cdnjs.cloudflare.com", html_text)

    def test_after_action_report_and_replay(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="skycon_p6_"))
        try:
            bb = BlackboxLogger(root_dir=tmp, run_id="p6test", flush_interval_s=0.5)
            bb.log_telemetry({"mode": "GUIDED", "armed": True, "relative_alt": 3.0, "ground_speed": 1.8}, force=True)
            bb.log_event("SUPERVISOR_TRANSITION", {"from": "PREP", "to": "TAKEOFF", "reason": "START"})
            bb.log_event("QR_REPORTED", {"digits": "53", "raw": "CODE:53"})
            bb.close()

            runs = list_runs(tmp)
            self.assertEqual(len(runs), 1)
            loaded = load_run("latest", root_dir=tmp)
            self.assertEqual(len(loaded["telemetry"]), 1)
            report_html = render_after_action_html("latest", root_dir=tmp)
            self.assertIn("SKYCON ADDC 2026 — After-Action Report", report_html)
            self.assertIn("53", report_html)
            self.assertIn("<svg", report_html)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_server_local_upload_status_and_execute_without_cloud(self) -> None:
        from backend.mavlink_multiplexer import mavlink_mux
        from backend.server import app

        with patch.object(
            mavlink_mux,
            "upload_mission_verified",
            return_value={"ok": True, "status": "VERIFIED", "expected_count": 5, "verified_count": 5, "error_message": None},
        ), patch.object(
            mavlink_mux,
            "execute_verified_mission",
            return_value={"ok": True, "result": {"mode": "AUTO", "active_wp_seq": 2}},
        ):
            client = TestClient(app)
            up_resp = client.post("/api/mission/upload", json={"mission_type": "rectangle", "items": []})
            self.assertEqual(up_resp.status_code, 200)
            up_body = up_resp.json()
            self.assertTrue(up_body["verified"])
            upload_id = up_body["upload_id"]

            st_resp = client.get(f"/api/mission/upload-status/{upload_id}")
            self.assertEqual(st_resp.status_code, 200)
            self.assertEqual(st_resp.json()["status"], "VERIFIED")

            ex_resp = client.post("/api/mission/execute", json={"upload_id": upload_id})
            self.assertEqual(ex_resp.status_code, 200)
            cmd_id = ex_resp.json()["cmd_id"]

            cmd_resp = client.get(f"/api/command/status/{cmd_id}")
            self.assertEqual(cmd_resp.status_code, 200)
            self.assertEqual(cmd_resp.json()["status"], "COMPLETED")


if __name__ == "__main__":
    unittest.main()
