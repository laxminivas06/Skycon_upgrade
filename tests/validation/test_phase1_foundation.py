"""
Phase 1 Foundation Tests:
1. config/arena.yaml loading, validation, and CLI output
2. BlackboxLogger (.tlog, 10 Hz telemetry.csv, events.jsonl, evidence PNG, 1s flush)
3. MavlinkMultiplexer --sim SITL UDP link, 1 Hz heartbeat, message rate stats,
   monotonic TelemetrySyncBuffer interpolation, and link-drop recovery (< 5s)
"""

from __future__ import annotations

import csv
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

import numpy as np
from pymavlink import mavutil
from pymavlink.dialects.v20 import ardupilotmega as apm

from backend.arena_config import ArenaConfigError, load_arena_config
from backend.blackbox import BlackboxLogger
from backend.mavlink_multiplexer import MavlinkMultiplexer


def _free_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _MiniTcpSitl:
    """Minimal real-MAVLink-v2 TCP server simulating ArduPilot SITL (tcp:127.0.0.1:5760)."""

    def __init__(self, listen_port: int):
        self.srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", listen_port))
        self.srv.listen(4)
        self.srv.settimeout(0.1)
        self.conn: socket.socket | None = None
        self.mav = apm.MAVLink(None, srcSystem=1, srcComponent=1)
        self.rx_mav = apm.MAVLink(None)
        self.paused = False
        self.running = True
        self.rx_gcs_heartbeats = 0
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
        if self.conn is None or self.paused:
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
                    c.settimeout(0.05)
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
                for m in self.rx_mav.parse_buffer(data) or []:
                    if m.get_type() == "HEARTBEAT":
                        self.rx_gcs_heartbeats += 1
            except socket.timeout:
                pass
            except OSError:
                self.conn = None
                continue

            now = time.monotonic()
            if self.conn is not None and not self.paused and (now - last_tx) >= 0.08:
                last_tx = now
                boot_ms = int((now - t0) * 1000)
                self._send(
                    self.mav.heartbeat_encode(
                        mavutil.mavlink.MAV_TYPE_QUADROTOR,
                        mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
                        0,
                        4,  # GUIDED
                        mavutil.mavlink.MAV_STATE_ACTIVE,
                    )
                )
                self._send(
                    self.mav.attitude_encode(boot_ms, 0.05, -0.02, 1.57, 0.0, 0.0, 0.0)
                )
                self._send(
                    self.mav.global_position_int_encode(
                        boot_ms,
                        int(17.3850 * 1e7),
                        int(78.4867 * 1e7),
                        550000,
                        3200,
                        100,
                        -50,
                        0,
                        9000,
                    )
                )


class TestPhase1Foundation(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = Path(tempfile.mkdtemp(prefix="skycon_phase1_"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_arena_config_loads_and_validates(self) -> None:
        cfg = load_arena_config()
        self.assertIn(cfg.arena_mode, ("outdoor_gps", "indoor_flow"))
        self.assertGreaterEqual(cfg.max_alt_m, cfg.search_alt_m)
        self.assertGreaterEqual(cfg.search_alt_m, cfg.decode_alt_m)
        self.assertGreater(cfg.qr_side_m, 0.0)
        self.assertLessEqual(cfg.mission_hard_rtl_s, 300)

        with self.assertRaises(ArenaConfigError):
            load_arena_config(overrides={"search_alt_m": 1.0, "decode_alt_m": 2.5})
        with self.assertRaises(ArenaConfigError):
            load_arena_config(overrides={"arena_mode": "invalid_mode"})

        proc = subprocess.run(
            [sys.executable, "-m", "backend.arena_config", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertEqual(parsed["camera"]["width"], 1280)

    def test_blackbox_logger_writes_all_artifacts_and_flushes(self) -> None:
        bb = BlackboxLogger(root_dir=self.tmpdir, run_id="unit01", flush_interval_s=0.2)
        try:
            bb.log_tlog(b"\xfd\x09\x00\x00\x00\xff\xbe\x00\x00\x00", utc_us=1_700_000_000_000_000)
            ok1 = bb.log_telemetry({"mode": "GUIDED", "armed": True, "lat": 17.385, "lon": 78.4867, "relative_alt": 3.0}, force=True)
            ok2 = bb.log_telemetry({"mode": "GUIDED", "armed": True, "lat": 17.385, "lon": 78.4867, "relative_alt": 3.1}, force=False)
            self.assertTrue(ok1)
            self.assertFalse(ok2)  # 10 Hz throttle blocks immediate duplicate
            bb.log_event("TEST_DECISION", {"state": "SEARCH"})

            frame = np.zeros((120, 160, 3), dtype=np.uint8)
            ev_path = bb.save_evidence_frame(frame, label="qr_42", metadata={"digits": "42"})
            self.assertIsNotNone(ev_path)
            self.assertTrue(ev_path.exists())

            time.sleep(0.35)  # Allow periodic flush before close
            self.assertGreater(bb.tlog_path.stat().st_size, 8)
            self.assertGreater(bb.events_path.stat().st_size, 10)
        finally:
            bb.close()

        raw_tlog = bb.tlog_path.read_bytes()
        ts_us = struct.unpack(">Q", raw_tlog[:8])[0]
        self.assertEqual(ts_us, 1_700_000_000_000_000)

        with open(bb.csv_path, encoding="utf-8") as fp:
            rows = list(csv.DictReader(fp))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["mode"], "GUIDED")

        lines = bb.events_path.read_text(encoding="utf-8").splitlines()
        event_types = [json.loads(line)["event_type"] for line in lines]
        self.assertIn("BLACKBOX_STARTED", event_types)
        self.assertIn("TEST_DECISION", event_types)
        self.assertIn("EVIDENCE_SAVED", event_types)

    def test_sitl_link_telemetry_interpolation_and_reconnect_under_5s(self) -> None:
        port = _free_tcp_port()
        sitl = _MiniTcpSitl(port)
        sitl.start()

        bb = BlackboxLogger(root_dir=self.tmpdir, run_id="sitl01", flush_interval_s=0.2)
        mux = MavlinkMultiplexer()
        mux.link_loss_timeout_s = 1.0
        mux.enable_sim(f"tcp:127.0.0.1:{port}")
        mux.attach_blackbox(bb)

        try:
            mux.start()
            deadline = time.time() + 5.0
            while time.time() < deadline:
                st = mux.get_state()
                if st["connected"] and st["packets_received_total"] >= 6 and sitl.rx_gcs_heartbeats >= 1:
                    break
                time.sleep(0.05)

            st = mux.get_state()
            self.assertTrue(st["connected"])
            self.assertTrue(st["sim_mode"])
            self.assertGreaterEqual(sitl.rx_gcs_heartbeats, 1)
            self.assertGreater(st["msg_rates_hz"].get("HEARTBEAT", 0.0), 0.0)

            interp = mux.interpolate_telemetry(time.monotonic())
            self.assertAlmostEqual(interp.latitude, 17.3850, places=3)
            self.assertAlmostEqual(interp.altitude_agl_m, 3.2, places=1)

            # Simulate unplugging the link for 1.3s then restoring it
            prev_packets = st["packets_received_total"]
            sitl.paused = True
            time.sleep(1.35)
            sitl.paused = False

            t_restore = time.time()
            recovered = False
            while time.time() - t_restore < 5.0:
                st2 = mux.get_state()
                if st2["connected"] and st2["reconnect_count"] >= 1 and st2["packets_received_total"] > prev_packets:
                    recovered = True
                    break
                time.sleep(0.05)

            self.assertTrue(recovered, "MAVLink link did not recover within 5 seconds after unplug")
        finally:
            mux.stop()
            bb.close()
            sitl.stop()

        self.assertGreater(bb.tlog_packets_written, 0)
        self.assertGreater(bb.csv_rows_written, 0)


if __name__ == "__main__":
    unittest.main()
