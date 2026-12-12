"""
Phase 2 Parameter Profile & Tooling Tests:
1. Validates params/skycon_competition.parm and params/skycon_indoor_flow.parm
2. Runs tools/apply_params.py and tools/verify_params.py against an in-process
   MAVLink v2 TCP SITL parameter server and confirms 100% PASS
3. Verifies backend/main.py refuses arming (HTTP 403) when ALLOW_PHYSICAL_ARMING=False
"""

from __future__ import annotations

import socket
import threading
import time
import unittest

from pymavlink import mavutil
from pymavlink.dialects.v20 import ardupilotmega as apm

from backend.arena_config import load_arena_config
from tools.apply_params import apply_params_on_link
from tools.verify_params import (
    check_arena_consistency,
    connect_mavlink,
    load_parm_file,
    verify_params_on_link,
)


def _free_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _FakeSitlParamServer:
    """In-memory MAVLink v2 TCP server handling PARAM_SET and PARAM_REQUEST_READ."""

    def __init__(self, port: int, initial_params: dict[str, float]):
        self.srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", port))
        self.srv.listen(2)
        self.srv.settimeout(0.1)
        self.params = dict(initial_params)
        self.mav = apm.MAVLink(None, srcSystem=1, srcComponent=1)
        self.rx_mav = apm.MAVLink(None)
        self.running = True
        self.conn: socket.socket | None = None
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

    def _send_param_value(self, name: str) -> None:
        if self.conn is None or name not in self.params:
            return
        keys = list(self.params.keys())
        idx = keys.index(name)
        msg = self.mav.param_value_encode(
            name.encode("ascii")[:16].ljust(16, b"\x00"),
            float(self.params[name]),
            mavutil.mavlink.MAV_PARAM_TYPE_REAL32,
            len(keys),
            idx,
        )
        self.conn.sendall(msg.pack(self.mav))

    def _loop(self) -> None:
        last_hb = 0.0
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

            now = time.monotonic()
            if now - last_hb >= 0.1:
                last_hb = now
                try:
                    hb = self.mav.heartbeat_encode(
                        mavutil.mavlink.MAV_TYPE_QUADROTOR,
                        mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
                        0,
                        4,
                        mavutil.mavlink.MAV_STATE_ACTIVE,
                    )
                    self.conn.sendall(hb.pack(self.mav))
                except OSError:
                    self.conn = None
                    continue

            try:
                data = self.conn.recv(4096)
                if not data:
                    self.conn.close()
                    self.conn = None
                    continue
                for msg in self.rx_mav.parse_buffer(data) or []:
                    mtype = msg.get_type()
                    if mtype == "PARAM_REQUEST_READ":
                        raw_id = getattr(msg, "param_id", b"")
                        pid = (
                            raw_id.decode("ascii", errors="ignore")
                            if isinstance(raw_id, bytes)
                            else str(raw_id)
                        ).rstrip("\x00").strip()
                        self._send_param_value(pid)
                    elif mtype == "PARAM_SET":
                        raw_id = getattr(msg, "param_id", b"")
                        pid = (
                            raw_id.decode("ascii", errors="ignore")
                            if isinstance(raw_id, bytes)
                            else str(raw_id)
                        ).rstrip("\x00").strip()
                        self.params[pid] = float(msg.param_value)
                        self._send_param_value(pid)
            except socket.timeout:
                pass
            except OSError:
                self.conn = None


class TestPhase2Params(unittest.TestCase):
    def test_competition_and_indoor_parm_consistency(self) -> None:
        arena_cfg = load_arena_config()
        comp = load_parm_file("params/skycon_competition.parm")
        self.assertEqual(check_arena_consistency(comp, arena_cfg), [])
        self.assertEqual(comp["SERIAL2_PROTOCOL"], 2.0)
        self.assertEqual(comp["SERIAL2_BAUD"], 921.0)
        self.assertEqual(comp["ARMING_CHECK"], 1.0)

        indoor = load_parm_file("params/skycon_indoor_flow.parm")
        self.assertEqual(check_arena_consistency(indoor, arena_cfg), [])
        self.assertEqual(indoor["EK3_SRC1_VELXY"], 5.0)
        self.assertEqual(indoor["ARMING_CHECK"], 1.0)

    def test_apply_and_verify_params_on_sitl_all_pass(self) -> None:
        expected = load_parm_file("params/skycon_competition.parm")
        # Seed SITL with wrong baud & speed initially so apply_params must update them
        initial = {k: v for k, v in expected.items()}
        initial["SERIAL2_BAUD"] = 57.0
        initial["WPNAV_SPEED"] = 400.0

        port = _free_tcp_port()
        srv = _FakeSitlParamServer(port, initial)
        srv.start()
        master = connect_mavlink(f"tcp:127.0.0.1:{port}", timeout_s=5.0)
        try:
            ok_before, rows_before = verify_params_on_link(master, expected, timeout_per_param=0.8)
            self.assertFalse(ok_before)
            fail_names = {r["name"] for r in rows_before if r["status"] == "FAIL"}
            self.assertEqual(fail_names, {"SERIAL2_BAUD", "WPNAV_SPEED"})

            ok_after, rows_after = apply_params_on_link(master, expected, timeout_per_param=0.8)
            self.assertTrue(ok_after)
            self.assertTrue(all(r["status"] == "PASS" for r in rows_after))
        finally:
            master.close()
            srv.stop()

    def test_main_py_refuses_arm_when_bench_lock_enabled(self) -> None:
        from backend import main as main_mod
        from backend.mavlink_multiplexer import mavlink_mux
        from backend.settings import settings

        orig_allow = settings.ALLOW_PHYSICAL_ARMING
        orig_conn = mavlink_mux.is_connected
        try:
            settings.ALLOW_PHYSICAL_ARMING = False
            mavlink_mux.is_connected = True
            client = main_mod.app.test_client()
            resp = client.post("/api/command/arm", json={"arm": True, "force": False})
            self.assertEqual(resp.status_code, 403)
            body = resp.get_json()
            self.assertFalse(body["success"])
            self.assertEqual(body["data"]["detail"], "ARMING_DISABLED_ON_BENCH")
        finally:
            settings.ALLOW_PHYSICAL_ARMING = orig_allow
            mavlink_mux.is_connected = orig_conn


if __name__ == "__main__":
    unittest.main()
