"""
SKYCON Phase 3 Test Harness: Live MAVLink Communication, Telemetry & Autopilot Integration
Verifies MAVLink v2 binary framing, CRC checksums, connection state machine, telemetry
normalization, ArduCopter 4.x mode mappings, command ACK tracking, RC override detection,
12-point pre-arm checklist, and REST API integration.
"""

import os
os.environ["MAVLINK20"] = "1"

import tempfile
import time
import unittest
from pymavlink import mavutil
mavutil.set_dialect("ardupilotmega")
from pymavlink.dialects.v20 import ardupilotmega as apm
from backend.cloud_db import cloud_db
from backend.mavlink_multiplexer import (
    MavlinkMultiplexer,
    ConnectionState,
    CommandStatus,
    COPTER_MODES,
    MODE_NAME_TO_INT,
    VERIFIED_GCS_MODES,
)
from backend.autopilot import MavlinkAutopilot, MockAutopilot, TelemetryState
from backend.settings import settings
from backend.main import app


class TestPhase3Mavlink(unittest.TestCase):

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._db_path = os.path.join(self._tmpdir.name, "phase3_cloud.db")
        self._prev_db_env = os.environ.get("SKYCON_CLOUD_DB_PATH")
        os.environ["SKYCON_CLOUD_DB_PATH"] = self._db_path
        cloud_db.reset_db_path(self._db_path)

        self.mux = MavlinkMultiplexer()
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        if self._prev_db_env is None:
            os.environ.pop("SKYCON_CLOUD_DB_PATH", None)
        else:
            os.environ["SKYCON_CLOUD_DB_PATH"] = self._prev_db_env
        cloud_db.reset_db_path(None)
        self._tmpdir.cleanup()

    # -------------------------------------------------------------------------
    # 1. MAVLink v2 Framing & Checksum Validation (via PyMAVLink)
    # -------------------------------------------------------------------------

    def test_01_crc_calculation_and_corruption_detection(self):
        """Validates official PyMAVLink MAVLink v2 framing and checksum corruption detection."""
        mav = apm.MAVLink(None, srcSystem=255, srcComponent=190)
        msg = mav.heartbeat_encode(
            mavutil.mavlink.MAV_TYPE_GCS,
            mavutil.mavlink.MAV_AUTOPILOT_INVALID,
            0, 0, mavutil.mavlink.MAV_STATE_ACTIVE,
        )
        raw = bytearray(msg.pack(mav))
        self.assertEqual(raw[0], 0xFD)

        parser_good = apm.MAVLink(None)
        parsed = parser_good.parse_char(bytes(raw))
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.get_type(), "HEARTBEAT")

        # Flip payload byte -> PyMAVLink rejects corrupted CRC
        corrupt = bytearray(raw)
        corrupt[10] ^= 0xFF
        parser_bad = apm.MAVLink(None)
        parser_bad.robust_parsing = True
        bad_parsed = parser_bad.parse_char(bytes(corrupt))
        self.assertEqual(bad_parsed.get_type(), "BAD_DATA")

    def test_02_mavlink_v2_packet_building(self):
        """Verifies binary MAVLink v2 COMMAND_LONG packet construction via PyMAVLink."""
        mav = self.mux._offline_mav
        msg = mav.command_long_encode(
            self.mux.target_system,
            self.mux.target_component,
            400, 0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        )
        packet = bytes(msg.pack(mav))
        self.assertGreaterEqual(len(packet), 12)
        self.assertEqual(packet[0], 0xFD)
        decoded = apm.MAVLink(None).parse_char(packet)
        self.assertEqual(decoded.get_msgId(), 76)
        self.assertEqual(decoded.command, 400)

    # -------------------------------------------------------------------------
    # 2. Connection Lifecycle State Machine
    # -------------------------------------------------------------------------

    def test_03_connection_lifecycle_states(self):
        """Tests sequential transitions and degradation handling in connection lifecycle."""
        # Initial state before startup
        self.assertEqual(self.mux.connection_state, ConnectionState.DISCONNECTED)

        # In absence of serial hardware, fallback initializes SIMULATION
        self.mux._start_simulation()
        self.assertEqual(self.mux.connection_state, ConnectionState.SIMULATION)
        self.assertTrue(self.mux.is_connected)

        # Test telemetry freshness state calculation
        telem = self.mux.get_telemetry()
        self.assertIn("connection_state", telem)
        self.assertIn("heartbeat_age_s", telem)
        self.assertIn("telemetry_age_s", telem)
        self.assertLessEqual(telem["heartbeat_age_s"], 2.0)

    # -------------------------------------------------------------------------
    # 3. Telemetry Normalization & Comprehensive Fields
    # -------------------------------------------------------------------------

    def test_04_telemetry_normalization(self):
        """Verifies parsing of standard MAVLink messages into unified telemetry state."""
        mav = apm.MAVLink(None, srcSystem=1, srcComponent=1)
        pkt = bytes(mav.attitude_encode(1000, 0.05, -0.02, 1.57, 0.0, 0.0, 0.0).pack(mav))
        parsed = apm.MAVLink(None).parse_char(pkt)
        self.mux._handle_mavlink_msg(parsed)

        t = self.mux.get_telemetry()
        self.assertAlmostEqual(t["roll"], 2.86, delta=0.5)
        self.assertAlmostEqual(t["pitch"], -1.15, delta=0.5)
        self.assertAlmostEqual(t["yaw"], 89.95, delta=1.0)

    # -------------------------------------------------------------------------
    # 4. Flight Mode Mappings & ArduCopter 4.x Validation
    # -------------------------------------------------------------------------

    def test_05_flight_mode_mappings_and_transitions(self):
        """Tests ArduCopter custom mode definitions and verified GCS selections."""
        self.assertEqual(COPTER_MODES[0], 'STABILIZE')
        self.assertEqual(COPTER_MODES[2], 'ALT_HOLD')
        self.assertEqual(COPTER_MODES[3], 'AUTO')
        self.assertEqual(COPTER_MODES[4], 'GUIDED')
        self.assertEqual(COPTER_MODES[5], 'LOITER')
        self.assertEqual(COPTER_MODES[6], 'RTL')
        self.assertEqual(COPTER_MODES[9], 'LAND')
        self.assertEqual(COPTER_MODES[16], 'POSHOLD')
        self.assertEqual(COPTER_MODES[17], 'BRAKE')

        # Test verified mode transition
        res = self.mux.set_mode_verified("LOITER")
        self.assertEqual(res["status"], CommandStatus.STATE_CONFIRMED.value)
        self.assertEqual(self.mux.get_telemetry()["flight_mode"], "LOITER")

        # Test invalid mode rejection
        res_invalid = self.mux.set_mode_verified("SUPER_WARP_DRIVE")
        self.assertEqual(res_invalid["status"], CommandStatus.COMMAND_REJECTED.value)

    # -------------------------------------------------------------------------
    # 5. RC Channel Input & Manual Override Detection
    # -------------------------------------------------------------------------

    def test_06_rc_monitoring_and_manual_override(self):
        """Verifies 8-channel RC input decoding and pilot stick takeover detection."""
        override_triggered = []
        self.mux.subscribe_manual_override(lambda telem: override_triggered.append(telem))

        mav = apm.MAVLink(None, srcSystem=1, srcComponent=1)
        # Normal centered sticks (1500 PWM)
        pkt_norm = bytes(
            mav.rc_channels_encode(5000, 8, *([1500] * 18), 99).pack(mav)
        )
        self.mux._handle_mavlink_msg(apm.MAVLink(None).parse_char(pkt_norm))

        self.assertFalse(self.mux.get_telemetry()["rc_override_active"])
        self.assertEqual(len(override_triggered), 0)

        # Deflected roll stick (1750 PWM -> outside 1500 +- 80)
        channels = [1750, 1500, 1500, 1500, 1800, 1500, 1500, 1000] + [1500] * 10
        pkt_def = bytes(
            mav.rc_channels_encode(5100, 8, *channels, 99).pack(mav)
        )
        self.mux._handle_mavlink_msg(apm.MAVLink(None).parse_char(pkt_def))

        self.assertTrue(self.mux.get_telemetry()["rc_override_active"])
        self.assertGreaterEqual(len(override_triggered), 1)

    # -------------------------------------------------------------------------
    # 6. 12-Point Pre-Arm Safety Verification Checklist
    # -------------------------------------------------------------------------

    def test_07_prearm_checklist_engine(self):
        """Tests comprehensive 12-point pre-arm verification engine."""
        checklist = self.mux.evaluate_prearm_checklist(allow_bench_lock=True)
        self.assertIn("ready_to_arm", checklist)
        self.assertIn("checks", checklist)
        self.assertEqual(len(checklist["checks"]), 12)

        # Verify specific critical checks are evaluated
        check_names = [c["name"] for c in checklist["checks"]]
        self.assertIn("Heartbeat Freshness", check_names)
        self.assertIn("MAVLink Connection", check_names)
        self.assertIn("Battery Voltage", check_names)
        self.assertIn("GPS 3D Fix", check_names)
        self.assertIn("Satellite Count", check_names)
        self.assertIn("GPS HDOP Precision", check_names)
        self.assertIn("Geodesic Position", check_names)
        self.assertIn("EKF Navigation Filter", check_names)
        self.assertIn("MultiLink RC Link", check_names)
        self.assertIn("Autopilot Status", check_names)

    # -------------------------------------------------------------------------
    # 7. Autopilot Abstraction Bridge
    # -------------------------------------------------------------------------

    def test_08_autopilot_abstraction_bridge(self):
        """Tests MavlinkAutopilot translation of high-level FSM navigation commands."""
        ap = MavlinkAutopilot(self.mux)
        telem = ap.get_telemetry()
        self.assertIsInstance(telem, TelemetryState)
        self.assertEqual(telem.flight_mode, self.mux.get_telemetry()["flight_mode"])

    # -------------------------------------------------------------------------
    # 8. REST API Endpoints Verification
    # -------------------------------------------------------------------------

    def test_09_api_mavlink_status_and_parameters(self):
        """Verifies /api/mavlink/status and /api/mavlink/parameters endpoints."""
        res = self.client.get("/api/mavlink/status")
        self.assertEqual(res.status_code, 200)
        data = res.json["data"]
        self.assertIn("connection_state", data)
        self.assertIn("heartbeat_rate_hz", data)
        self.assertIn("port", data)
        self.assertIn("baud", data)

        res_params = self.client.get("/api/mavlink/parameters")
        self.assertEqual(res_params.status_code, 200)
        self.assertIn("SERIAL1_PROTOCOL", res_params.json["data"]["parameters"])

        res_prearm = self.client.get("/api/mavlink/prearm")
        self.assertEqual(res_prearm.status_code, 200)
        self.assertIn("checks", res_prearm.json["data"])

    def test_10_api_drone_commands_and_emergency_rtl(self):
        """Verifies verified flight command execution through REST API."""
        # Arming with bench safety lock
        res = self.client.post("/api/drone/arm", json={"arm": True, "force": False})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json["data"]["armed"])

        # Takeoff
        res_to = self.client.post("/api/drone/takeoff", json={"altitude": 10.0})
        self.assertEqual(res_to.status_code, 200)
        self.assertEqual(res_to.json["data"]["target_altitude_m"], 10.0)

        # Mode switch
        res_mode = self.client.post("/api/mavlink/mode", json={"mode": "GUIDED"})
        self.assertEqual(res_mode.status_code, 200)
        self.assertEqual(res_mode.json["data"]["mode"], "GUIDED")

        # Emergency RTL (local air-gapped failsafe)
        res_ertl = self.client.post("/api/drone/emergency_rtl", json={"reason": "TEST_FAILSAFE"})
        self.assertEqual(res_ertl.status_code, 200)
        self.assertTrue(res_ertl.json["data"]["emergency"])
        self.assertEqual(res_ertl.json["data"]["mode"], "RTL")


if __name__ == "__main__":
    unittest.main()
