"""
SKYCON ADDC 2026 — Competition Arena Configuration Loader & Validator

Loads `config/arena.yaml` (or SKYCON_ARENA_CONFIG env override), validates all
rulebook/safety constraints, and exposes a CLI to print the effective config.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ARENA_CONFIG_PATH = REPO_ROOT / "config" / "arena.yaml"

VALID_ARENA_MODES = ("outdoor_gps", "indoor_flow")
VALID_DIGIT_ORDERS = ("uav_first", "uav_last")
VALID_RECON_SHAPES = ("rectangle",)


class ArenaConfigError(ValueError):
    """Raised when config/arena.yaml fails validation or cannot be loaded."""


@dataclass
class ReconAreaConfig:
    shape: str = "rectangle"
    width_m: float = 30.0
    length_m: float = 20.0


@dataclass
class CameraConfig:
    fov_h_deg: float = 68.0
    fov_v_deg: float = 54.0
    width: int = 1280
    height: int = 720


@dataclass
class ArenaConfig:
    arena_mode: str = "outdoor_gps"
    launch_point: Any = "assigned_at_event"
    recon_area: ReconAreaConfig = field(default_factory=ReconAreaConfig)
    max_alt_m: float = 15.0
    search_alt_m: float = 3.0
    decode_alt_m: float = 2.0
    qr_side_m: float = 0.25
    qr_payload_format: str = "auto"
    digit_order: str = "uav_first"
    mission_hard_rtl_s: int = 260
    prep_time_s: int = 120
    landing_zone_radius_m: float = 3.0
    camera: CameraConfig = field(default_factory=CameraConfig)
    source_path: str = str(DEFAULT_ARENA_CONFIG_PATH)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_arena_config(cfg: ArenaConfig) -> ArenaConfig:
    """Validates all arena, altitude, timing, and camera bounds."""
    if cfg.arena_mode not in VALID_ARENA_MODES:
        raise ArenaConfigError(
            f"Invalid arena_mode {cfg.arena_mode!r}; expected one of {VALID_ARENA_MODES}"
        )
    if cfg.recon_area.shape not in VALID_RECON_SHAPES:
        raise ArenaConfigError(
            f"Invalid recon_area.shape {cfg.recon_area.shape!r}; expected {VALID_RECON_SHAPES}"
        )
    if cfg.recon_area.width_m <= 0 or cfg.recon_area.length_m <= 0:
        raise ArenaConfigError("recon_area.width_m and length_m must be > 0")

    if cfg.decode_alt_m <= 0:
        raise ArenaConfigError("decode_alt_m must be > 0")
    if cfg.search_alt_m < cfg.decode_alt_m:
        raise ArenaConfigError(
            f"search_alt_m ({cfg.search_alt_m}) must be >= decode_alt_m ({cfg.decode_alt_m})"
        )
    if cfg.max_alt_m < cfg.search_alt_m:
        raise ArenaConfigError(
            f"max_alt_m ({cfg.max_alt_m}) must be >= search_alt_m ({cfg.search_alt_m})"
        )

    if cfg.qr_side_m <= 0:
        raise ArenaConfigError("qr_side_m must be > 0")
    if cfg.digit_order not in VALID_DIGIT_ORDERS:
        raise ArenaConfigError(
            f"Invalid digit_order {cfg.digit_order!r}; expected one of {VALID_DIGIT_ORDERS}"
        )
    if cfg.mission_hard_rtl_s <= 0 or cfg.mission_hard_rtl_s > 300:
        raise ArenaConfigError(
            f"mission_hard_rtl_s ({cfg.mission_hard_rtl_s}) must be in (0, 300]"
        )
    if cfg.prep_time_s <= 0:
        raise ArenaConfigError("prep_time_s must be > 0")
    if cfg.landing_zone_radius_m <= 0:
        raise ArenaConfigError("landing_zone_radius_m must be > 0")

    if not (10.0 <= cfg.camera.fov_h_deg <= 170.0):
        raise ArenaConfigError(f"camera.fov_h_deg ({cfg.camera.fov_h_deg}) out of [10, 170]")
    if not (10.0 <= cfg.camera.fov_v_deg <= 170.0):
        raise ArenaConfigError(f"camera.fov_v_deg ({cfg.camera.fov_v_deg}) out of [10, 170]")
    if cfg.camera.width <= 0 or cfg.camera.height <= 0:
        raise ArenaConfigError("camera.width and camera.height must be > 0")

    return cfg


def load_arena_config(
    path: Optional[os.PathLike | str] = None,
    overrides: Optional[Dict[str, Any]] = None,
) -> ArenaConfig:
    """Loads, merges, and validates the competition arena configuration."""
    resolved = Path(
        path or os.environ.get("SKYCON_ARENA_CONFIG") or DEFAULT_ARENA_CONFIG_PATH
    )
    if not resolved.exists():
        raise ArenaConfigError(f"Arena config file not found: {resolved}")

    raw = yaml.safe_load(resolved.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ArenaConfigError(f"Expected YAML mapping at top level of {resolved}")

    if overrides:
        for k, v in overrides.items():
            if isinstance(v, dict) and isinstance(raw.get(k), dict):
                raw[k] = {**raw[k], **v}
            else:
                raw[k] = v

    recon_raw = raw.get("recon_area") or {}
    cam_raw = raw.get("camera") or {}

    try:
        cfg = ArenaConfig(
            arena_mode=str(raw.get("arena_mode", "outdoor_gps")).strip(),
            launch_point=raw.get("launch_point", "assigned_at_event"),
            recon_area=ReconAreaConfig(
                shape=str(recon_raw.get("shape", "rectangle")).strip(),
                width_m=float(recon_raw.get("width_m", 30.0)),
                length_m=float(recon_raw.get("length_m", 20.0)),
            ),
            max_alt_m=float(raw.get("max_alt_m", 15.0)),
            search_alt_m=float(raw.get("search_alt_m", 3.0)),
            decode_alt_m=float(raw.get("decode_alt_m", 2.0)),
            qr_side_m=float(raw.get("qr_side_m", 0.25)),
            qr_payload_format=str(raw.get("qr_payload_format", "auto")).strip(),
            digit_order=str(raw.get("digit_order", "uav_first")).strip(),
            mission_hard_rtl_s=int(raw.get("mission_hard_rtl_s", 260)),
            prep_time_s=int(raw.get("prep_time_s", 120)),
            landing_zone_radius_m=float(raw.get("landing_zone_radius_m", 3.0)),
            camera=CameraConfig(
                fov_h_deg=float(cam_raw.get("fov_h_deg", 68.0)),
                fov_v_deg=float(cam_raw.get("fov_v_deg", 54.0)),
                width=int(cam_raw.get("width", 1280)),
                height=int(cam_raw.get("height", 720)),
            ),
            source_path=str(resolved),
        )
    except (TypeError, ValueError) as exc:
        raise ArenaConfigError(f"Malformed numeric/typed field in {resolved}: {exc}") from exc

    return validate_arena_config(cfg)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and print effective SKYCON arena.yaml config")
    parser.add_argument("--config", type=str, default=None, help="Path to arena.yaml")
    parser.add_argument("--json", action="store_true", help="Output as JSON instead of YAML")
    args = parser.parse_args(argv)

    try:
        cfg = load_arena_config(args.config)
    except ArenaConfigError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    data = cfg.to_dict()
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(yaml.safe_dump(data, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
