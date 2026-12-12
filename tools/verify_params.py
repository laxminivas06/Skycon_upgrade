"""
SKYCON ADDC 2026 — Pixhawk Parameter Verification Tool

Reads expected parameters from a .parm file (default: params/skycon_competition.parm),
queries each parameter from Pixhawk/SITL via MAVLink PARAM_REQUEST_READ, and
prints PASS or FAIL per item.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

os.environ.setdefault("MAVLINK20", "1")
from pymavlink import mavutil

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DEFAULT_PARAM_FILE = REPO_ROOT / "params" / "skycon_competition.parm"
DEFAULT_SITL_URL = "tcp:127.0.0.1:5760"


def load_parm_file(file_path: os.PathLike | str) -> Dict[str, float]:
    """Parses a comma-delimited .parm/.param file ignoring blank lines and comments."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Parameter file not found: {path}")

    params: Dict[str, float] = {}
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "," not in line:
            continue
        name, val_str = line.split(",", 1)
        name = name.strip()
        if not name:
            continue
        try:
            params[name] = float(val_str.strip())
        except ValueError as exc:
            raise ValueError(f"{path}:{line_no}: invalid float for {name}: {val_str!r}") from exc
    return params


def check_arena_consistency(params: Dict[str, float], arena_cfg: Any = None) -> List[str]:
    """Checks internal safety invariants between RTL_ALT, FENCE_ALT_MAX, ARMING_CHECK, and arena.yaml."""
    warnings: List[str] = []
    if params.get("ARMING_CHECK", 1.0) == 0.0:
        warnings.append("FAIL: ARMING_CHECK=0 disables ArduPilot pre-arm safety checks.")

    rtl_m = params.get("RTL_ALT", 0.0) / 100.0
    fence_alt = params.get("FENCE_ALT_MAX", 999.0)
    if rtl_m >= fence_alt:
        warnings.append(
            f"FAIL: RTL_ALT ({rtl_m:.1f}m) >= FENCE_ALT_MAX ({fence_alt:.1f}m) would breach geofence!"
        )

    if arena_cfg is not None and fence_alt > arena_cfg.max_alt_m:
        warnings.append(
            f"FAIL: FENCE_ALT_MAX ({fence_alt:.1f}m) > arena.yaml max_alt_m ({arena_cfg.max_alt_m:.1f}m)."
        )
    return warnings


def connect_mavlink(port: str, baud: int = 921600, timeout_s: float = 5.0) -> Any:
    """Opens a pymavlink connection and waits for autopilot HEARTBEAT."""
    mavutil.set_dialect("ardupilotmega")
    master = mavutil.mavlink_connection(
        port,
        baud=baud,
        source_system=255,
        source_component=190,
        dialect="ardupilotmega",
    )
    hb = master.wait_heartbeat(timeout=timeout_s)
    if hb is None:
        master.close()
        raise TimeoutError(f"No MAVLink HEARTBEAT received on {port} within {timeout_s}s")
    return master


def read_param_value(
    master: Any,
    param_name: str,
    timeout_s: float = 1.5,
) -> Optional[float]:
    """Requests a single parameter via PARAM_REQUEST_READ and returns its float value or None."""
    encoded = param_name.encode("ascii")[:16]
    master.mav.param_request_read_send(
        master.target_system or 1,
        master.target_component or 1,
        encoded,
        -1,
    )
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        remaining = max(0.05, deadline - time.monotonic())
        msg = master.recv_match(type="PARAM_VALUE", blocking=True, timeout=remaining)
        if msg is None:
            break
        raw_id = getattr(msg, "param_id", "")
        if isinstance(raw_id, bytes):
            pid = raw_id.decode("ascii", errors="ignore").rstrip("\x00").strip()
        else:
            pid = str(raw_id).rstrip("\x00").strip()
        if pid == param_name:
            return float(msg.param_value)
    return None


def verify_params_on_link(
    master: Any,
    expected_params: Dict[str, float],
    timeout_per_param: float = 1.5,
) -> Tuple[bool, List[Dict[str, Any]]]:
    """Verifies every expected parameter on an open MAVLink connection."""
    results: List[Dict[str, Any]] = []
    all_passed = True

    for name, expected in expected_params.items():
        actual = read_param_value(master, name, timeout_s=timeout_per_param)
        tol = max(1e-3, 1e-4 * abs(expected))
        passed = actual is not None and abs(actual - expected) <= tol
        if not passed:
            all_passed = False
        results.append(
            {
                "name": name,
                "expected": expected,
                "actual": actual,
                "status": "PASS" if passed else "FAIL",
            }
        )
    return all_passed, results


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Verify Pixhawk parameters against .parm profile")
    parser.add_argument("--file", default=str(DEFAULT_PARAM_FILE), help="Path to .parm file")
    parser.add_argument("--port", default="/dev/serial0", help="Serial port (default: /dev/serial0)")
    parser.add_argument("--baud", type=int, default=921600, help="Baud rate (default: 921600)")
    parser.add_argument("--sim", action="store_true", help="Connect to SITL URL instead of serial")
    parser.add_argument("--sitl-url", default=DEFAULT_SITL_URL, help="SITL URL (default: tcp:127.0.0.1:5760)")
    parser.add_argument("--arena-check", action="store_true", help="Validate consistency against config/arena.yaml")
    args = parser.parse_args(argv)

    expected = load_parm_file(args.file)

    if args.arena_check:
        from backend.arena_config import load_arena_config

        arena_cfg = load_arena_config()
        issues = check_arena_consistency(expected, arena_cfg)
        for issue in issues:
            print(issue)
        if issues:
            return 1

    target = args.sitl_url if args.sim else args.port
    master = connect_mavlink(target, baud=args.baud)
    try:
        ok, rows = verify_params_on_link(master, expected)
    finally:
        master.close()

    for row in rows:
        actual_str = f"{row['actual']}" if row["actual"] is not None else "MISSING"
        print(f"{row['status']:4s} | {row['name']:18s} | expected={row['expected']} | actual={actual_str}")

    passed_count = sum(1 for r in rows if r["status"] == "PASS")
    print(f"\nSummary: {passed_count}/{len(rows)} PASS")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
