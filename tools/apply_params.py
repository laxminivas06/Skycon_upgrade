"""
SKYCON ADDC 2026 — Pixhawk Parameter Applier

Applies a .parm file (default: params/skycon_competition.parm) to Pixhawk or
ArduPilot SITL via MAVLink PARAM_SET and verifies every write via PARAM_VALUE.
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

from tools.verify_params import (
    DEFAULT_PARAM_FILE,
    DEFAULT_SITL_URL,
    check_arena_consistency,
    connect_mavlink,
    load_parm_file,
    verify_params_on_link,
)


def apply_params_on_link(
    master: Any,
    params: Dict[str, float],
    timeout_per_param: float = 1.5,
) -> Tuple[bool, List[Dict[str, Any]]]:
    """Writes each parameter with PARAM_SET and confirms via PARAM_VALUE."""
    for name, val in params.items():
        encoded = name.encode("ascii")[:16]
        master.mav.param_set_send(
            master.target_system or 1,
            master.target_component or 1,
            encoded,
            float(val),
            mavutil.mavlink.MAV_PARAM_TYPE_REAL32,
        )
        deadline = time.monotonic() + timeout_per_param
        while time.monotonic() < deadline:
            msg = master.recv_match(
                type="PARAM_VALUE",
                blocking=True,
                timeout=max(0.05, deadline - time.monotonic()),
            )
            if msg is None:
                break
            raw_id = getattr(msg, "param_id", "")
            pid = (
                raw_id.decode("ascii", errors="ignore")
                if isinstance(raw_id, bytes)
                else str(raw_id)
            ).rstrip("\x00").strip()
            if pid == name:
                break

    return verify_params_on_link(master, params, timeout_per_param=timeout_per_param)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Apply .parm file to Pixhawk/SITL and verify")
    parser.add_argument("--file", default=str(DEFAULT_PARAM_FILE), help="Path to .parm file")
    parser.add_argument("--port", default="/dev/serial0", help="Serial port (default: /dev/serial0)")
    parser.add_argument("--baud", type=int, default=921600, help="Baud rate (default: 921600)")
    parser.add_argument("--sim", action="store_true", help="Connect to SITL URL instead of serial")
    parser.add_argument("--sitl-url", default=DEFAULT_SITL_URL, help="SITL URL (default: tcp:127.0.0.1:5760)")
    parser.add_argument("--dry-run", action="store_true", help="Validate .parm & arena.yaml only")
    args = parser.parse_args(argv)

    params = load_parm_file(args.file)
    from backend.arena_config import load_arena_config

    issues = check_arena_consistency(params, load_arena_config())
    if issues:
        for issue in issues:
            print(issue)
        return 1

    if args.dry_run:
        print(f"DRY-RUN OK: {len(params)} parameters validated from {args.file}")
        return 0

    target = args.sitl_url if args.sim else args.port
    master = connect_mavlink(target, baud=args.baud)
    try:
        ok, rows = apply_params_on_link(master, params)
    finally:
        master.close()

    for row in rows:
        print(f"{row['status']:4s} | {row['name']:18s} | expected={row['expected']} | actual={row['actual']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
