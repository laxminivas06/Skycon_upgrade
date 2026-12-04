#!/usr/bin/env python3
"""
SKYCON Raspberry Pi 4 <-> Pixhawk 2.4.8 TELEM2 Hardware Preflight Diagnostic Tool
===================================================================================
Standalone CLI run directly on the Raspberry Pi 4 (e.g. via SSH) before field flights:
  1. Serial port R/W access (`/dev/serial0` or URI).
  2. MAVLink v2 Heartbeat (`<= 5.0s`) and framing verification (`0xFD`).
  3. Core Pixhawk parameters: `SERIAL2_PROTOCOL` (2), `SERIAL2_BAUD` (57/115),
     `WPNAV_RADIUS` (warn > 200 cm, rec 150 cm), `WPNAV_SPEED` (rec 200 cm/s).
  4. `GPS_RAW_INT` lock check (`fix >= 3`, `sats >= 10`, `hdop < 1.4`); supports `--bench`
     indoor mode (downgrades weak/no GPS to `WARN` instead of `FAIL`).
  5. `RC_CHANNELS` neutral trim check (`chan1_raw` and `chan2_raw` within `1450..1550` us).
  6. `MISSION_REQUEST_LIST` EEPROM stored item count verification.
  7. HTTPS cloud reachability (`GET <cloud-url>/api/telemetry` status & latency ms).

Exit code:
  0 -> Zero FAIL checks (PASS / WARN only)
  1 -> One or more critical FAIL checks
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

# MUST be set before importing pymavlink so ArduPilot dialect uses MAVLink v2 (0xFD)
os.environ["MAVLINK20"] = "1"
from pymavlink import mavutil  # noqa: E402

MAV_CMD_SET_MESSAGE_INTERVAL = getattr(mavutil.mavlink, "MAV_CMD_SET_MESSAGE_INTERVAL", 511)
NETWORK_URI_PREFIXES = ("udp:", "udpin:", "udpout:", "tcp:", "tcpin:", "tcpout:")


@dataclass
class CheckResult:
    name: str
    status: str  # "PASS" | "WARN" | "FAIL"
    detail: str


def _send_mav(fn: Callable[..., Any], *args: Any) -> None:
    try:
        fn(*args)
    except TypeError:
        # Fallback when MAVLink v1 signature omits extra extension fields (e.g. mission_type)
        if len(args) > 2:
            fn(*args[:-1])
        else:
            raise


def _decode_param_id(raw: Any) -> str:
    if isinstance(raw, bytes):
        return raw.decode("ascii", errors="ignore").rstrip("\x00").strip()
    return str(raw).rstrip("\x00").strip()


def _is_network_uri(port: str) -> bool:
    return port.strip().lower().startswith(NETWORK_URI_PREFIXES)


def _request_streams(master: Any, target_sys: int, target_comp: int) -> None:
    for msg_id, hz in ((24, 2), (65, 5), (33, 5), (1, 2)):
        try:
            _send_mav(
                master.mav.command_long_send,
                target_sys,
                target_comp,
                MAV_CMD_SET_MESSAGE_INTERVAL,
                0,
                float(msg_id),
                float(int(1_000_000 / hz)),
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
            )
        except Exception:
            pass
    for stream_id, rate in ((1, 2), (2, 2), (3, 5), (6, 5)):
        try:
            _send_mav(
                master.mav.request_data_stream_send,
                target_sys,
                target_comp,
                stream_id,
                rate,
                1,
            )
        except Exception:
            pass


def _pump_messages(master: Any, state: Dict[str, Any], duration_s: float) -> None:
    deadline = time.monotonic() + max(0.0, duration_s)
    while time.monotonic() < deadline:
        rem = max(0.01, min(0.1, deadline - time.monotonic()))
        msg = master.recv_match(blocking=True, timeout=rem)
        if msg is None:
            continue
        mtype = msg.get_type()
        if mtype == "PARAM_VALUE":
            pid = _decode_param_id(getattr(msg, "param_id", ""))
            if pid:
                state["params"][pid] = float(msg.param_value)
        elif mtype == "GPS_RAW_INT":
            state["gps"] = msg
        elif mtype == "RC_CHANNELS":
            state["rc"] = msg
        elif mtype == "MISSION_COUNT":
            state["mission_count"] = int(msg.count)


def _fetch_param(
    master: Any, target_sys: int, target_comp: int, param_name: str, state: Dict[str, Any]
) -> Optional[float]:
    if param_name in state["params"]:
        return state["params"][param_name]
    param_bytes = param_name.encode("ascii")[:16].ljust(16, b"\x00")
    for _ in range(2):
        try:
            _send_mav(
                master.mav.param_request_read_send,
                target_sys,
                target_comp,
                param_bytes,
                -1,
            )
        except Exception:
            break
        end = time.monotonic() + 1.2
        while time.monotonic() < end:
            _pump_messages(master, state, min(0.1, max(0.01, end - time.monotonic())))
            if param_name in state["params"]:
                return state["params"][param_name]
    return None


def _check_cloud_reachability(
    cloud_url: str, opener: Optional[urllib.request.OpenerDirector] = None
) -> CheckResult:
    url = f"{cloud_url.rstrip('/')}/api/telemetry"
    active_opener = opener or urllib.request.build_opener()
    req = urllib.request.Request(url, method="GET")
    t0 = time.monotonic()
    try:
        with active_opener.open(req, timeout=6.0) as resp:
            latency_ms = (time.monotonic() - t0) * 1000.0
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                body = json.loads(raw)
            except Exception:
                body = {}
            link_alive = body.get("link_alive")
            return CheckResult(
                name="Cloud HTTPS Relay",
                status="PASS",
                detail=f"GET {url} -> HTTP {resp.status} ({latency_ms:.0f} ms, link_alive={link_alive})",
            )
    except urllib.error.HTTPError as err:
        latency_ms = (time.monotonic() - t0) * 1000.0
        return CheckResult(
            name="Cloud HTTPS Relay",
            status="FAIL",
            detail=f"GET {url} -> HTTP {err.code} ({latency_ms:.0f} ms)",
        )
    except Exception as exc:
        latency_ms = (time.monotonic() - t0) * 1000.0
        return CheckResult(
            name="Cloud HTTPS Relay",
            status="FAIL",
            detail=f"GET {url} unreachable after {latency_ms:.0f} ms: {exc}",
        )


def run_preflight_checks(
    port: str = "/dev/serial0",
    baud: int = 57600,
    cloud_url: str = "https://teamskycon.pythonanywhere.com",
    bench: bool = False,
    master: Any = None,
    http_opener: Optional[urllib.request.OpenerDirector] = None,
) -> List[CheckResult]:
    results: List[CheckResult] = []
    owns_master = master is None

    # 1. Serial Port R/W Access (or open check)
    if master is not None:
        results.append(CheckResult("Serial Port R/W", "PASS", f"Attached MAVLink stream ({port})"))
    elif _is_network_uri(port):
        results.append(CheckResult("Serial Port R/W", "PASS", f"Network MAVLink endpoint ({port})"))
    else:
        if os.name != "nt":
            if not os.path.exists(port):
                results.append(
                    CheckResult(
                        "Serial Port R/W",
                        "FAIL",
                        f"{port} does not exist (enable UART in raspi-config & disable serial console)",
                    )
                )
                results.append(_check_cloud_reachability(cloud_url, opener=http_opener))
                return results
            if not os.access(port, os.R_OK | os.W_OK):
                results.append(
                    CheckResult(
                        "Serial Port R/W",
                        "FAIL",
                        f"Permission denied on {port} (run: sudo usermod -aG dialout $USER)",
                    )
                )
                results.append(_check_cloud_reachability(cloud_url, opener=http_opener))
                return results
        results.append(CheckResult("Serial Port R/W", "PASS", f"{port} accessible at {baud} baud"))

    # Open MAVLink connection if not injected
    try:
        if master is None:
            master = mavutil.mavlink_connection(
                port,
                baud=int(baud),
                dialect="ardupilotmega",
                source_system=255,
                source_component=190,
            )
    except Exception as exc:
        results.append(
            CheckResult("MAVLink v2 Heartbeat", "FAIL", f"Failed to open {port} @ {baud}: {exc}")
        )
        results.append(_check_cloud_reachability(cloud_url, opener=http_opener))
        return results

    try:
        # 2. MAVLink v2 Heartbeat (<= 5s)
        hb = None
        hb_deadline = time.monotonic() + 5.0
        while time.monotonic() < hb_deadline:
            cand = master.recv_match(
                type="HEARTBEAT",
                blocking=True,
                timeout=max(0.05, min(0.5, hb_deadline - time.monotonic())),
            )
            if cand is None:
                continue
            if int(getattr(cand, "type", 0)) == mavutil.mavlink.MAV_TYPE_GCS:
                continue
            hb = cand
            break

        if hb is None:
            results.append(
                CheckResult(
                    "MAVLink v2 Heartbeat",
                    "FAIL",
                    "No Pixhawk HEARTBEAT within 5.0s (check TX/RX crossover, GND, and SERIAL2_BAUD)",
                )
            )
            results.append(_check_cloud_reachability(cloud_url, opener=http_opener))
            return results

        target_sys = int(getattr(hb, "get_srcSystem", lambda: 1)())
        target_comp = int(getattr(hb, "get_srcComponent", lambda: 1)())
        magic = hb._msgbuf[0] if getattr(hb, "_msgbuf", None) else None
        is_v2 = (magic == 0xFD) or ("v20" in type(getattr(hb, "_header", object())).__module__)
        if is_v2:
            results.append(
                CheckResult(
                    "MAVLink v2 Heartbeat",
                    "PASS",
                    f"SYS={target_sys} COMP={target_comp} framing=MAVLink2 (0xFD)",
                )
            )
        else:
            results.append(
                CheckResult(
                    "MAVLink v2 Heartbeat",
                    "FAIL",
                    f"Heartbeat received as MAVLink v1 ({magic}); set SERIAL2_PROTOCOL=2 (MAVLink2)",
                )
            )

        _request_streams(master, target_sys, target_comp)
        state: Dict[str, Any] = {
            "params": {},
            "gps": None,
            "rc": None,
            "mission_count": None,
        }

        # 3. Core Pixhawk Parameters
        s2_proto = _fetch_param(master, target_sys, target_comp, "SERIAL2_PROTOCOL", state)
        if s2_proto is not None and int(round(s2_proto)) == 2:
            results.append(CheckResult("SERIAL2_PROTOCOL", "PASS", "2 (MAVLink2)"))
        else:
            results.append(
                CheckResult(
                    "SERIAL2_PROTOCOL",
                    "FAIL",
                    f"got={s2_proto} (expected 2 for MAVLink2 on TELEM2)",
                )
            )

        s2_baud = _fetch_param(master, target_sys, target_comp, "SERIAL2_BAUD", state)
        if s2_baud is not None and int(round(s2_baud)) in (57, 115):
            results.append(CheckResult("SERIAL2_BAUD", "PASS", f"{int(round(s2_baud))} (TELEM2 UART)"))
        else:
            results.append(
                CheckResult(
                    "SERIAL2_BAUD",
                    "FAIL",
                    f"got={s2_baud} (expected 57 for 57600 baud or 115 for 115200 baud)",
                )
            )

        wp_rad = _fetch_param(master, target_sys, target_comp, "WPNAV_RADIUS", state)
        if wp_rad is None:
            results.append(
                CheckResult("WPNAV_RADIUS", "WARN", "Unreadable; recommend setting 150 cm (<=200 cm)")
            )
        elif wp_rad <= 200.0:
            results.append(CheckResult("WPNAV_RADIUS", "PASS", f"{wp_rad:.0f} cm (<=200 cm)"))
        else:
            results.append(
                CheckResult(
                    "WPNAV_RADIUS",
                    "WARN",
                    f"{wp_rad:.0f} cm > 200 cm (corners may round wide on 8-15m shapes; recommend 150 cm)",
                )
            )

        wp_spd = _fetch_param(master, target_sys, target_comp, "WPNAV_SPEED", state)
        if wp_spd is None:
            results.append(
                CheckResult("WPNAV_SPEED", "WARN", "Unreadable; recommend 200 cm/s (2.0 m/s)")
            )
        elif 0.0 < wp_spd <= 500.0:
            results.append(
                CheckResult(
                    "WPNAV_SPEED",
                    "PASS",
                    f"{wp_spd:.0f} cm/s ({wp_spd / 100.0:.2f} m/s; field rec: 200 cm/s)",
                )
            )
        else:
            results.append(
                CheckResult(
                    "WPNAV_SPEED",
                    "WARN",
                    f"{wp_spd:.0f} cm/s high for tight competition shapes (recommend 200 cm/s)",
                )
            )

        # Wait up to 2.5s more if GPS_RAW_INT or RC_CHANNELS haven't arrived yet
        wait_deadline = time.monotonic() + 2.5
        while time.monotonic() < wait_deadline and (state["gps"] is None or state["rc"] is None):
            _pump_messages(master, state, 0.15)

        # 4. GPS_RAW_INT
        gps = state["gps"]
        if gps is None:
            results.append(
                CheckResult(
                    "GPS_RAW_INT",
                    "WARN" if bench else "FAIL",
                    "No GPS_RAW_INT message received (--bench mode allows indoors)"
                    if bench
                    else "No GPS_RAW_INT message received",
                )
            )
        else:
            fix = int(getattr(gps, "fix_type", 0))
            sats = int(getattr(gps, "satellites_visible", 0))
            eph = int(getattr(gps, "eph", 65535))
            hdop = round(eph / 100.0, 2) if eph != 65535 else 99.9
            gps_ok = fix >= 3 and sats >= 10 and hdop < 1.4
            detail = f"fix={fix}, sats={sats}, hdop={hdop:.2f}"
            if gps_ok:
                results.append(CheckResult("GPS_RAW_INT", "PASS", detail))
            else:
                results.append(
                    CheckResult(
                        "GPS_RAW_INT",
                        "WARN" if bench else "FAIL",
                        f"{detail} (requires fix>=3, sats>=10, hdop<1.4 outdoors)",
                    )
                )

        # 5. RC_CHANNELS Neutral Check (1450-1550 us)
        rc = state["rc"]
        if rc is None:
            results.append(
                CheckResult(
                    "RC_CHANNELS Trim",
                    "FAIL",
                    "No RC_CHANNELS telemetry (turn on RC transmitter and verify bind/receiver)",
                )
            )
        else:
            ch1 = int(getattr(rc, "chan1_raw", 0))
            ch2 = int(getattr(rc, "chan2_raw", 0))
            ch1_ok = 1450 <= ch1 <= 1550
            ch2_ok = 1450 <= ch2 <= 1550
            if ch1_ok and ch2_ok:
                results.append(
                    CheckResult("RC_CHANNELS Trim", "PASS", f"CH1(Roll)={ch1} us, CH2(Pitch)={ch2} us")
                )
            else:
                results.append(
                    CheckResult(
                        "RC_CHANNELS Trim",
                        "FAIL",
                        f"CH1={ch1} us, CH2={ch2} us outside neutral 1450-1550 us (causes 'Arm: Pitch/Roll is not neutral')",
                    )
                )

        # 6. MISSION_REQUEST_LIST EEPROM Read-Back Count
        state["mission_count"] = None
        for _ in range(2):
            try:
                _send_mav(master.mav.mission_request_list_send, target_sys, target_comp, 0)
            except Exception:
                break
            end = time.monotonic() + 1.5
            while time.monotonic() < end and state["mission_count"] is None:
                _pump_messages(master, state, 0.1)
            if state["mission_count"] is not None:
                break

        if state["mission_count"] is not None:
            results.append(
                CheckResult(
                    "EEPROM Mission List",
                    "PASS",
                    f"MISSION_COUNT={state['mission_count']} stored waypoint(s)",
                )
            )
        else:
            results.append(
                CheckResult(
                    "EEPROM Mission List",
                    "FAIL",
                    "Pixhawk did not respond to MISSION_REQUEST_LIST within 3.0s",
                )
            )
    finally:
        if owns_master and master is not None:
            try:
                master.close()
            except Exception:
                pass

    # 7. HTTPS Cloud Reachability
    results.append(_check_cloud_reachability(cloud_url, opener=http_opener))
    return results


def format_report(results: List[CheckResult], bench: bool = False) -> str:
    lines = [
        "",
        "=" * 78,
        f"SKYCON RPi 4 Hardware Preflight Diagnostic ({'BENCH MODE' if bench else 'FLIGHT MODE'})",
        "=" * 78,
    ]
    for r in results:
        lines.append(f"[{r.status:4s}] {r.name:22s} | {r.detail}")
    counts = {
        "PASS": sum(1 for r in results if r.status == "PASS"),
        "WARN": sum(1 for r in results if r.status == "WARN"),
        "FAIL": sum(1 for r in results if r.status == "FAIL"),
    }
    lines.append("-" * 78)
    lines.append(f"Summary: PASS={counts['PASS']}  WARN={counts['WARN']}  FAIL={counts['FAIL']}")
    lines.append("=" * 78)
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="SKYCON Raspberry Pi 4 -> Pixhawk 2.4.8 UART & Cloud Preflight Diagnostic"
    )
    parser.add_argument(
        "--port",
        default="/dev/serial0",
        help="Serial device path or pymavlink URI (default: /dev/serial0)",
    )
    parser.add_argument(
        "--baud",
        type=int,
        default=57600,
        help="UART baud rate matching SERIAL2_BAUD (default: 57600)",
    )
    parser.add_argument(
        "--cloud-url",
        default="https://teamskycon.pythonanywhere.com",
        help="PythonAnywhere Cloud Relay URL (default: https://teamskycon.pythonanywhere.com)",
    )
    parser.add_argument(
        "--bench",
        action="store_true",
        help="Indoor bench mode (downgrade weak/absent GPS_RAW_INT from FAIL to WARN)",
    )
    args = parser.parse_args(argv)

    results = run_preflight_checks(
        port=args.port,
        baud=args.baud,
        cloud_url=args.cloud_url,
        bench=args.bench,
    )
    print(format_report(results, bench=args.bench))
    has_fail = any(r.status == "FAIL" for r in results)
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
