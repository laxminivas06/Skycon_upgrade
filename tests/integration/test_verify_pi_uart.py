"""
Verification tests for `scripts/verify_pi_uart.py` against a live MAVLink v2 stream
and real localhost Flask `/api/telemetry` endpoint.
"""

from __future__ import annotations

import os
import threading
import time
import unittest
import urllib.request
from typing import Any, Dict

from werkzeug.serving import make_server

from backend.main import app as flask_app
from backend.mavlink_multiplexer import mavlink_mux as global_mux
from scripts.verify_pi_uart import run_preflight_checks
from tests.validation.test_pi_pymavlink_engine import create_inmemory_mavlink_pair


class _ParamCapablePixhawk:
    """Minimal MAVLink v2 responder emitting Heartbeat, GPS, RC, Params, and Mission Count."""

    def __init__(self, master: Any) -> None:
        self.master = master
        self.running = False
        self.thread: threading.Thread | None = None
        self.params: Dict[str, float] = {
            "SERIAL2_PROTOCOL": 2.0,
            "SERIAL2_BAUD": 57.0,
            "WPNAV_RADIUS": 150.0,
            "WPNAV_SPEED": 200.0,
        }
        self.gps_fix = 3
        self.sats = 12
        self.eph = 95  # 0.95 HDOP
        self.rc1 = 1500
        self.rc2 = 1502
        self.mission_count = 4

    def start(self) -> None:
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.5)

    def _loop(self) -> None:
        last_tx = 0.0
        while self.running:
            now = time.monotonic()
            if now - last_tx >= 0.05:
                last_tx = now
                boot_ms = int(now * 1000) & 0xFFFFFFFF
                self.master.mav.heartbeat_send(2, 3, 0, 4, 4)
                self.master.mav.gps_raw_int_send(
                    boot_ms * 1000,
                    self.gps_fix,
                    174450000,
                    783489000,
                    500000,
                    self.eph,
                    120,
                    0,
                    0,
                    self.sats,
                )
                self.master.mav.rc_channels_send(
                    boot_ms, 8, self.rc1, self.rc2, 1000, 1500, 1500, 1500, 1500, 1500,
                    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 99,
                )

            msg = self.master.recv_match(blocking=True, timeout=0.02)
            if msg is None:
                continue
            mtype = msg.get_type()
            if mtype == "PARAM_REQUEST_READ":
                pid = getattr(msg, "param_id", b"")
                if isinstance(pid, bytes):
                    name = pid.decode("ascii", errors="ignore").rstrip("\x00").strip()
                else:
                    name = str(pid).rstrip("\x00").strip()
                if name in self.params:
                    self.master.mav.param_value_send(
                        name.encode("ascii").ljust(16, b"\x00"),
                        float(self.params[name]),
                        9,
                        len(self.params),
                        0,
                    )
            elif mtype == "MISSION_REQUEST_LIST":
                try:
                    self.master.mav.mission_count_send(255, 190, self.mission_count, 0)
                except TypeError:
                    self.master.mav.mission_count_send(255, 190, self.mission_count)


class TestVerifyPiUartCLI(unittest.TestCase):
    def setUp(self) -> None:
        self._prev_conn = global_mux.is_connected
        global_mux.is_connected = False
        self.gcs_master, self.pix_master = create_inmemory_mavlink_pair()
        self.pix = _ParamCapablePixhawk(self.pix_master)
        self.pix.start()

        self.httpd = make_server("127.0.0.1", 0, flask_app, threaded=True)
        self.cloud_url = f"http://127.0.0.1:{self.httpd.server_port}"
        self.http_thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.http_thread.start()
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def tearDown(self) -> None:
        self.pix.stop()
        for m in (self.gcs_master, self.pix_master):
            try:
                m.close()
            except Exception:
                pass
        try:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.http_thread.join(timeout=1.5)
        except Exception:
            pass
        global_mux.is_connected = self._prev_conn

    def test_01_all_checks_pass_outdoor_flight_mode(self) -> None:
        res = run_preflight_checks(
            port="/dev/serial0",
            baud=57600,
            cloud_url=self.cloud_url,
            bench=False,
            master=self.gcs_master,
            http_opener=self.opener,
        )
        statuses = {r.name: r.status for r in res}
        self.assertEqual(statuses["MAVLink v2 Heartbeat"], "PASS")
        self.assertEqual(statuses["SERIAL2_PROTOCOL"], "PASS")
        self.assertEqual(statuses["SERIAL2_BAUD"], "PASS")
        self.assertEqual(statuses["WPNAV_RADIUS"], "PASS")
        self.assertEqual(statuses["WPNAV_SPEED"], "PASS")
        self.assertEqual(statuses["GPS_RAW_INT"], "PASS")
        self.assertEqual(statuses["RC_CHANNELS Trim"], "PASS")
        self.assertEqual(statuses["EEPROM Mission List"], "PASS")
        self.assertEqual(statuses["Cloud HTTPS Relay"], "PASS")

    def test_02_bench_flag_downgrades_gps_and_rc_trim_still_fails(self) -> None:
        self.pix.gps_fix = 1
        self.pix.sats = 3
        self.pix.rc1 = 1620  # Outside 1450..1550 us neutral band

        res = run_preflight_checks(
            port="/dev/serial0",
            baud=57600,
            cloud_url=self.cloud_url,
            bench=True,
            master=self.gcs_master,
            http_opener=self.opener,
        )
        statuses = {r.name: r.status for r in res}
        self.assertEqual(statuses["GPS_RAW_INT"], "WARN")
        self.assertEqual(statuses["RC_CHANNELS Trim"], "FAIL")

    def test_03_strict_flight_mode_fails_weak_gps(self) -> None:
        self.pix.gps_fix = 2
        self.pix.sats = 6
        res = run_preflight_checks(
            port="/dev/serial0",
            baud=57600,
            cloud_url=self.cloud_url,
            bench=False,
            master=self.gcs_master,
            http_opener=self.opener,
        )
        statuses = {r.name: r.status for r in res}
        self.assertEqual(statuses["GPS_RAW_INT"], "FAIL")
        self.assertEqual(statuses["RC_CHANNELS Trim"], "PASS")

    def test_04_wsgi_import_and_spa_index_nocache(self) -> None:
        import wsgi

        self.assertIs(wsgi.application, flask_app)
        req = urllib.request.Request(f"{self.cloud_url}/", method="GET")
        with self.opener.open(req, timeout=4.0) as resp:
            self.assertEqual(resp.status, 200)
            cc = resp.headers.get("Cache-Control", "")
            self.assertIn("no-cache", cc)
            self.assertIn("no-store", cc)
            html = resp.read().decode("utf-8", errors="replace")
            self.assertIn("<div id=\"root\">", html)


if __name__ == "__main__":
    unittest.main()
