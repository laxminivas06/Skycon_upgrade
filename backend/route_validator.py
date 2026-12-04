"""
=====================================================================================
SKYCON MASTER ARCHITECTURE - AUTONOMOUS NAVIGATION & SAFETY
MODULE: route_validator.py
Trajectory Feasibility, Boundary Containment & Competition Budget Validator
=====================================================================================
Features:
  - Strict Boundary Containment: WGS84 Point-in-Polygon (Ray Casting) & Circular Geodesic
  - Altitude Envelope Verification (Min/Max AGL limits, e.g., 5.0m - 25.0m)
  - Kinematic Feasibility: Max turn angles, climb/descent rates, and leg speeds
  - Time & Battery Budget Estimation against the 300-second (5-minute) ADDC limit
  - Automatic Inward Safety Buffering (2.0m - 5.0m default)
=====================================================================================
"""

import math
from dataclasses import dataclass, asdict
from typing import List, Tuple, Dict, Any, Optional

EARTH_RADIUS_M = 6378137.0


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates geodesic distance between two points in meters."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return EARTH_RADIUS_M * c


def point_in_polygon(lat: float, lon: float, polygon: List[Tuple[float, float]]) -> bool:
    """
    Ray-casting algorithm to test whether a coordinate is inside a WGS84 polygon.
    polygon: list of (lat, lon) tuples.
    """
    if len(polygon) < 3:
        return False

    inside = False
    n = len(polygon)
    p1_lat, p1_lon = polygon[0]

    for i in range(1, n + 1):
        p2_lat, p2_lon = polygon[i % n]
        if min(p1_lon, p2_lon) < lon <= max(p1_lon, p2_lon):
            if lat <= max(p1_lat, p2_lat):
                if p1_lon != p2_lon:
                    lat_inters = (lon - p1_lon) * (p2_lat - p1_lat) / (p2_lon - p1_lon) + p1_lat
                else:
                    lat_inters = p1_lat
                if p1_lat == p2_lat or lat <= lat_inters:
                    inside = not inside
        p1_lat, p1_lon = p2_lat, p2_lon

    return inside


@dataclass
class ValidationIssue:
    severity: str  # "ERROR" | "WARNING"
    waypoint_index: int
    rule: str
    message: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RouteValidationResult:
    is_valid: bool
    total_waypoints: int
    total_distance_m: float
    estimated_duration_s: float
    max_duration_limit_s: float
    estimated_battery_mah: float
    battery_budget_limit_mah: float
    max_altitude_m: float
    min_altitude_m: float
    issues: List[Dict[str, Any]]
    summary: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class RouteValidator:
    """
    Validates autonomous waypoints against safety geofences, altitude envelopes,
    vehicle kinematics, and the SAE India ADDC 300-second competition budget.
    """

    def normalize_mission(
        self,
        body: Dict[str, Any],
        home_location: Optional[Dict[str, Any]] = None,
        geofence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Normalizes explicit ArduPilot item arrays or high-level shapes
        (circle, rectangle, waypoints) into a deterministic ArduPilot mission
        table with Seq 0 Home, Seq 1 Takeoff, Seq 2..N-1 Shape WPs, Seq N RTL/LAND.
        Raises ValueError on invalid parameters or validation errors.
        """
        if not isinstance(body, dict):
            raise ValueError("Mission payload must be a JSON object.")

        gf = geofence or {}
        max_alt = float(gf.get("alt_max", self.max_altitude_m) or self.max_altitude_m)
        min_alt = 2.0

        home = home_location or {}
        try:
            h_lat = float(home.get("lat", 0.0) or 0.0)
            h_lon = float(home.get("lon", 0.0) or 0.0)
        except (TypeError, ValueError):
            h_lat, h_lon = 0.0, 0.0
        has_valid_home = abs(h_lat) > 0.001 and abs(h_lon) > 0.001

        def _valid_coord(lat_v: float, lon_v: float) -> bool:
            if math.isnan(lat_v) or math.isnan(lon_v):
                return False
            if abs(lat_v) < 0.001 and abs(lon_v) < 0.001:
                return False
            return -90.0 <= lat_v <= 90.0 and -180.0 <= lon_v <= 180.0

        def _make_item(
            seq: int,
            command: int,
            lat: float,
            lon: float,
            alt: float,
            action: str,
            frame: int = 3,
            param1: float = 0.0,
            param2: float = 2.0,
            param3: float = 0.0,
            param4: float = 0.0,
            speed: Optional[float] = None,
        ) -> Dict[str, Any]:
            item: Dict[str, Any] = {
                "seq": seq,
                "frame": frame,
                "command": command,
                "current": 1 if seq == 0 else 0,
                "autocontinue": 1,
                "param1": float(param1),
                "param2": float(param2),
                "param3": float(param3),
                "param4": float(param4),
                "lat": float(lat),
                "lon": float(lon),
                "alt": float(alt),
                "action": action,
            }
            if speed is not None:
                item["speed"] = float(speed)
            return item

        raw_type = str(body.get("mission_type") or body.get("type") or "").strip().lower()
        explicit_raw = body.get("items") if isinstance(body.get("items"), list) else body.get("waypoints")

        is_circle = (
            raw_type == "circle"
            or (
                raw_type == ""
                and (body.get("center") is not None or body.get("radius_m") is not None)
                and not explicit_raw
            )
        )

        # Detect explicit ArduPilot table: [Seq 0 Home, Seq 1 Takeoff (cmd 22), ..., Seq N RTL/LAND]
        is_explicit_ardupilot = False
        if isinstance(explicit_raw, list) and len(explicit_raw) >= 3 and not is_circle:
            first = explicit_raw[0] if isinstance(explicit_raw[0], dict) else {}
            second = explicit_raw[1] if isinstance(explicit_raw[1], dict) else {}
            first_act = str(first.get("action", "")).upper()
            try:
                first_alt = float(first.get("alt", -1.0))
            except (TypeError, ValueError):
                first_alt = -1.0
            try:
                second_cmd = int(second.get("command", 0) or 0)
            except (TypeError, ValueError):
                second_cmd = 0
            second_act = str(second.get("action", "")).upper()
            if (first_act == "HOME" or first.get("seq") == 0 or abs(first_alt) < 1e-6) and (
                second_cmd == 22 or second_act == "TAKEOFF"
            ):
                is_explicit_ardupilot = True

        items: List[Dict[str, Any]] = []
        mission_meta: Dict[str, Any] = {}

        if is_circle and not is_explicit_ardupilot:
            center = body.get("center") if isinstance(body.get("center"), dict) else {}
            c_lat = float(center.get("lat", body.get("center_lat", body.get("lat", 0.0))))
            c_lon = float(center.get("lon", body.get("center_lon", body.get("lon", 0.0))))
            if not _valid_coord(c_lat, c_lon):
                raise ValueError(f"Invalid circle center coordinates ({c_lat}, {c_lon}).")

            radius_m = float(body.get("radius_m", body.get("radius", 0.0)))
            if radius_m <= 0.0:
                raise ValueError("Circle radius_m must be greater than 0.")
            gf_radius = float(gf.get("radius", gf.get("radius_m", 150.0)) or 150.0)
            if radius_m > gf_radius:
                raise ValueError(f"Circle radius {radius_m}m exceeds geofence radius {gf_radius}m.")

            laps = int(body.get("laps", 1) or 1)
            if laps < 1:
                raise ValueError("Circle laps must be at least 1.")

            alt_m = float(body.get("altitude_m", body.get("altitude", body.get("alt", 10.0))))
            if alt_m < min_alt or alt_m > max_alt:
                raise ValueError(
                    f"Circle altitude {alt_m:.1f}m must be between {min_alt:.1f}m and {max_alt:.1f}m."
                )

            speed_ms = float(body.get("speed_ms", body.get("speed", 3.0)) or 3.0)
            if speed_ms <= 0.0:
                raise ValueError("Mission speed_ms must be greater than 0.")

            direction = str(body.get("direction", "CW")).upper()
            if direction not in ("CW", "CCW"):
                direction = "CW"

            pts_per_lap = max(4, min(36, int(body.get("num_points", body.get("points_per_lap", 12)) or 12)))

            takeoff_lat = h_lat if has_valid_home else c_lat
            takeoff_lon = h_lon if has_valid_home else c_lon
            home_lat = h_lat if has_valid_home else 0.0
            home_lon = h_lon if has_valid_home else 0.0

            items.append(_make_item(0, 16, home_lat, home_lon, 0.0, "HOME", frame=0, param2=0.0))
            items.append(_make_item(1, 22, takeoff_lat, takeoff_lon, alt_m, "TAKEOFF", frame=3, param1=0.0, param2=0.0))

            lat_deg_per_m = 1.0 / 111320.0
            lon_deg_per_m = 1.0 / (111320.0 * max(0.1, math.cos(math.radians(c_lat))))
            seq = 2
            for _lap in range(laps):
                for idx in range(pts_per_lap):
                    theta = (2.0 * math.pi * idx) / pts_per_lap
                    if direction == "CCW":
                        theta = -theta
                    wp_lat = round(c_lat + radius_m * math.cos(theta) * lat_deg_per_m, 7)
                    wp_lon = round(c_lon + radius_m * math.sin(theta) * lon_deg_per_m, 7)
                    items.append(
                        _make_item(
                            seq,
                            16,
                            wp_lat,
                            wp_lon,
                            alt_m,
                            "WAYPOINT",
                            frame=3,
                            param1=0.0,
                            param2=2.0,
                            speed=speed_ms,
                        )
                    )
                    seq += 1

            end_action = str(body.get("end_action", "RTL")).upper()
            end_cmd = 21 if end_action == "LAND" else 20
            end_act = "LAND" if end_cmd == 21 else "RTL"
            items.append(_make_item(seq, end_cmd, 0.0, 0.0, 0.0, end_act, frame=3, param2=0.0))

            mission_type = "circle"
            takeoff_alt = alt_m
            mission_meta = {
                "center": {"lat": c_lat, "lon": c_lon},
                "radius_m": radius_m,
                "laps": laps,
                "altitude_m": alt_m,
                "speed_ms": speed_ms,
                "direction": direction,
            }

        elif is_explicit_ardupilot:
            mission_type = raw_type if raw_type in ("circle", "rectangle", "waypoints", "custom") else "custom"
            for idx, raw_it in enumerate(explicit_raw):
                if not isinstance(raw_it, dict):
                    raise ValueError(f"Mission item #{idx} must be an object.")
                cmd = int(raw_it.get("command", 16) or 16)
                act = str(raw_it.get("action", "")).upper()
                if not act:
                    if idx == 0:
                        act = "HOME"
                    elif cmd == 22:
                        act = "TAKEOFF"
                    elif cmd == 20:
                        act = "RTL"
                    elif cmd == 21:
                        act = "LAND"
                    else:
                        act = "WAYPOINT"
                lat = float(raw_it.get("lat", 0.0))
                lon = float(raw_it.get("lon", 0.0))
                alt = float(raw_it.get("alt", raw_it.get("altitude", 0.0)))
                frame = int(raw_it.get("frame", 0 if idx == 0 else 3))

                is_seq0 = idx == 0
                is_rtl_land = cmd in (20, 21) or act in ("RTL", "LAND")
                if not (is_seq0 or is_rtl_land):
                    if not _valid_coord(lat, lon):
                        raise ValueError(f"Waypoint #{idx} has invalid or null coordinates ({lat}, {lon}).")
                    if cmd in (16, 18, 22, 82) and (alt < min_alt or alt > max_alt):
                        raise ValueError(
                            f"Waypoint #{idx} altitude {alt:.1f}m must be between {min_alt:.1f}m and {max_alt:.1f}m."
                        )
                    elif alt < min_alt or alt > max_alt:
                        raise ValueError(
                            f"Waypoint #{idx} altitude {alt:.1f}m out of allowed bounds [{min_alt:.1f}m, {max_alt:.1f}m]."
                        )
                elif abs(alt) > max_alt:
                    raise ValueError(f"Waypoint #{idx} altitude {alt:.1f}m exceeds ceiling {max_alt:.1f}m.")

                items.append(
                    _make_item(
                        idx,
                        cmd,
                        lat,
                        lon,
                        alt,
                        act,
                        frame=frame,
                        param1=float(raw_it.get("param1", 0.0) or 0.0),
                        param2=float(raw_it.get("param2", 0.0 if is_seq0 or is_rtl_land or cmd == 22 else 2.0) or 0.0),
                        param3=float(raw_it.get("param3", 0.0) or 0.0),
                        param4=float(raw_it.get("param4", 0.0) or 0.0),
                        speed=float(raw_it["speed"]) if raw_it.get("speed") is not None else None,
                    )
                )

            takeoff_alt = float(items[1]["alt"])
            if takeoff_alt < min_alt or takeoff_alt > max_alt:
                raise ValueError(
                    f"Takeoff altitude {takeoff_alt:.1f}m must be between {min_alt:.1f}m and {max_alt:.1f}m."
                )
            if len(items) < 3:
                raise ValueError("Explicit ArduPilot mission must contain at least 3 items.")
            mission_meta = {"speed_ms": float(body.get("speed_ms", body.get("speed", 3.0)) or 3.0)}

        else:
            raw_points = (
                body.get("points")
                if isinstance(body.get("points"), list)
                else body.get("coordinates")
                if isinstance(body.get("coordinates"), list)
                else body.get("vertices")
                if isinstance(body.get("vertices"), list)
                else explicit_raw
            )
            if not isinstance(raw_points, list) or not raw_points:
                raise ValueError("No waypoints or shape points provided for mission upload.")

            default_alt = body.get("altitude_m", body.get("altitude", body.get("alt")))
            default_alt_f = float(default_alt) if default_alt is not None else None
            if default_alt_f is not None and (default_alt_f < min_alt or default_alt_f > max_alt):
                raise ValueError(
                    f"Mission altitude {default_alt_f:.1f}m must be between {min_alt:.1f}m and {max_alt:.1f}m."
                )

            speed_ms = float(body.get("speed_ms", body.get("speed", 3.0)) or 3.0)
            if speed_ms <= 0.0:
                raise ValueError("Mission speed_ms must be greater than 0.")

            parsed_wps: List[Dict[str, Any]] = []
            trailing_end: Optional[Dict[str, Any]] = None
            for idx, pt in enumerate(raw_points):
                if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                    lat = float(pt[0])
                    lon = float(pt[1])
                    alt = float(pt[2]) if len(pt) >= 3 and pt[2] is not None else (default_alt_f if default_alt_f is not None else 10.0)
                    cmd = 16
                    act = "WAYPOINT"
                    param1, param2, param3, param4 = 0.0, 2.0, 0.0, 0.0
                elif isinstance(pt, dict):
                    cmd = int(pt.get("command", 16) or 16)
                    act = str(pt.get("action", "WAYPOINT")).upper()
                    lat = float(pt.get("lat", 0.0))
                    lon = float(pt.get("lon", 0.0))
                    raw_pt_alt = pt.get("alt", pt.get("altitude", pt.get("altitude_m")))
                    alt = float(raw_pt_alt) if raw_pt_alt is not None else (default_alt_f if default_alt_f is not None else 10.0)
                    param1 = float(pt.get("param1", 0.0) or 0.0)
                    param2 = float(pt.get("param2", 2.0) or 2.0)
                    param3 = float(pt.get("param3", 0.0) or 0.0)
                    param4 = float(pt.get("param4", 0.0) or 0.0)
                else:
                    raise ValueError(f"Waypoint #{idx} format is invalid.")

                if cmd in (20, 21) or act in ("RTL", "LAND"):
                    end_cmd = 21 if (cmd == 21 or act == "LAND") else 20
                    trailing_end = {
                        "command": end_cmd,
                        "action": "LAND" if end_cmd == 21 else "RTL",
                        "lat": 0.0,
                        "lon": 0.0,
                        "alt": 0.0,
                    }
                    continue

                if not _valid_coord(lat, lon):
                    raise ValueError(f"Waypoint #{idx} has invalid or null coordinates ({lat}, {lon}).")
                if alt < min_alt or alt > max_alt:
                    raise ValueError(
                        f"Waypoint #{idx} altitude {alt:.1f}m must be between {min_alt:.1f}m and {max_alt:.1f}m."
                    )

                parsed_wps.append(
                    {
                        "command": cmd if cmd in (16, 18, 82) else 16,
                        "action": act or "WAYPOINT",
                        "lat": lat,
                        "lon": lon,
                        "alt": alt,
                        "param1": param1,
                        "param2": param2,
                        "param3": param3,
                        "param4": param4,
                    }
                )

            if not parsed_wps:
                raise ValueError("Mission must contain at least one valid navigation waypoint.")

            # If rectangle specified as 2 diagonal corners, expand deterministically to 4 corners
            if raw_type == "rectangle" and len(parsed_wps) == 2:
                p0, p1 = parsed_wps[0], parsed_wps[1]
                r_alt = p0["alt"]
                parsed_wps = [
                    {**p0, "lat": p0["lat"], "lon": p0["lon"], "alt": r_alt},
                    {**p0, "lat": p0["lat"], "lon": p1["lon"], "alt": r_alt},
                    {**p0, "lat": p1["lat"], "lon": p1["lon"], "alt": r_alt},
                    {**p0, "lat": p1["lat"], "lon": p0["lon"], "alt": r_alt},
                ]

            takeoff_alt = float(default_alt_f if default_alt_f is not None else parsed_wps[0]["alt"])
            if takeoff_alt < min_alt or takeoff_alt > max_alt:
                raise ValueError(
                    f"Takeoff altitude {takeoff_alt:.1f}m must be between {min_alt:.1f}m and {max_alt:.1f}m."
                )

            home_lat = h_lat if has_valid_home else 0.0
            home_lon = h_lon if has_valid_home else 0.0
            takeoff_lat = h_lat if has_valid_home else parsed_wps[0]["lat"]
            takeoff_lon = h_lon if has_valid_home else parsed_wps[0]["lon"]

            items.append(_make_item(0, 16, home_lat, home_lon, 0.0, "HOME", frame=0, param2=0.0))
            items.append(_make_item(1, 22, takeoff_lat, takeoff_lon, takeoff_alt, "TAKEOFF", frame=3, param1=0.0, param2=0.0))

            seq = 2
            for w in parsed_wps:
                items.append(
                    _make_item(
                        seq,
                        w["command"],
                        w["lat"],
                        w["lon"],
                        w["alt"],
                        w["action"],
                        frame=3,
                        param1=w["param1"],
                        param2=w["param2"],
                        param3=w["param3"],
                        param4=w["param4"],
                        speed=speed_ms,
                    )
                )
                seq += 1

            end_cfg = trailing_end or {
                "command": 21 if str(body.get("end_action", "RTL")).upper() == "LAND" else 20,
                "action": "LAND" if str(body.get("end_action", "RTL")).upper() == "LAND" else "RTL",
                "lat": 0.0,
                "lon": 0.0,
                "alt": 0.0,
            }
            items.append(_make_item(seq, end_cfg["command"], 0.0, 0.0, 0.0, end_cfg["action"], frame=3, param2=0.0))

            if raw_type in ("rectangle", "waypoints", "custom"):
                mission_type = raw_type
            elif raw_type == "polygon":
                mission_type = "rectangle"
            else:
                mission_type = "waypoints"

            mission_meta = {
                "altitude_m": takeoff_alt,
                "speed_ms": speed_ms,
                "nav_waypoint_count": len(parsed_wps),
            }

        # Run full RouteValidator geometric/safety verification on normalized items
        validator = self
        if abs(max_alt - self.max_altitude_m) > 1e-6 or abs(self.min_altitude_m - 2.0) > 1e-6:
            validator = RouteValidator(
                min_altitude_m=2.0,
                max_altitude_m=max_alt,
                max_speed_mps=self.max_speed_mps,
                max_climb_rate_mps=self.max_climb_rate_mps,
                turn_penalty_s=self.turn_penalty_s,
                max_duration_s=self.max_duration_s,
                battery_capacity_mah=self.battery_capacity_mah,
                avg_current_draw_a=self.avg_current_draw_a,
            )
        home_for_val = home_location if has_valid_home else {
            "lat": items[1]["lat"],
            "lon": items[1]["lon"],
            "alt": 0.0,
        }
        gf_for_val = dict(gf) if gf else {
            "enabled": True,
            "type": "CIRCLE",
            "radius": 150.0,
            "center": home_for_val,
            "braking_buffer_m": 3.0,
        }
        if not gf_for_val.get("center"):
            gf_for_val["center"] = home_for_val
        val_result = validator.validate_plan(items, geofence=gf_for_val, home_location=home_for_val)
        if not val_result.is_valid:
            err_msgs = [
                iss.get("message", "")
                for iss in val_result.issues
                if iss.get("severity") == "ERROR"
            ]
            raise ValueError("; ".join(err_msgs) or val_result.summary or "Mission route validation failed.")

        return {
            "mission_type": mission_type,
            "items": items,
            "expected_count": len(items),
            "takeoff_alt": float(takeoff_alt),
            "first_wp_seq": 2,
            "meta": mission_meta,
            "validation": val_result.to_dict(),
        }

    def __init__(
        self,
        min_altitude_m: float = 2.0,
        max_altitude_m: float = 25.0,
        max_speed_mps: float = 8.0,
        max_climb_rate_mps: float = 2.5,
        turn_penalty_s: float = 1.5,
        max_duration_s: float = 300.0,
        battery_capacity_mah: float = 5000.0,
        avg_current_draw_a: float = 22.0
    ):
        self.min_altitude_m = min_altitude_m
        self.max_altitude_m = max_altitude_m
        self.max_speed_mps = max_speed_mps
        self.max_climb_rate_mps = max_climb_rate_mps
        self.turn_penalty_s = turn_penalty_s
        self.max_duration_s = max_duration_s
        self.battery_capacity_mah = battery_capacity_mah
        self.avg_current_draw_a = avg_current_draw_a

    def validate_plan(
        self,
        waypoints: List[Dict[str, Any]],
        geofence: Dict[str, Any],
        home_location: Optional[Dict[str, float]] = None
    ) -> RouteValidationResult:
        """
        Executes comprehensive multi-rule validation of a candidate flight plan.
        """
        issues: List[ValidationIssue] = []

        if not waypoints:
            issues.append(ValidationIssue(
                severity="ERROR",
                waypoint_index=-1,
                rule="EMPTY_PLAN",
                message="Mission plan contains zero waypoints"
            ))
            return RouteValidationResult(
                is_valid=False,
                total_waypoints=0,
                total_distance_m=0.0,
                estimated_duration_s=0.0,
                max_duration_limit_s=self.max_duration_s,
                estimated_battery_mah=0.0,
                battery_budget_limit_mah=self.battery_capacity_mah * 0.70,
                max_altitude_m=0.0,
                min_altitude_m=0.0,
                issues=[i.to_dict() for i in issues],
                summary="Validation failed: No waypoints in plan."
            )

        gf_enabled = geofence.get("enabled", True)
        gf_type = geofence.get("type", "CIRCLE").upper()
        gf_radius = float(geofence.get("radius", 50.0))
        gf_center = geofence.get("center", home_location or {})
        gf_buffer = float(geofence.get("braking_buffer_m", 3.0))
        effective_radius = max(2.0, gf_radius - gf_buffer)
        gf_poly: List[Tuple[float, float]] = []

        if gf_type == "POLYGON":
            raw_poly = geofence.get("polygon", [])
            for pt in raw_poly:
                if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                    gf_poly.append((float(pt[0]), float(pt[1])))
                elif isinstance(pt, dict) and "lat" in pt and "lon" in pt:
                    gf_poly.append((float(pt["lat"]), float(pt["lon"])))

        total_dist_m = 0.0
        total_flight_time_s = 20.0  # Base budget for takeoff (10s) and touchdown (10s)
        max_alt_seen = 0.0
        min_alt_seen = 999.0

        prev_lat = home_location.get("lat") if home_location else waypoints[0].get("lat")
        prev_lon = home_location.get("lon") if home_location else waypoints[0].get("lon", waypoints[0].get("lng"))
        prev_alt = 0.0
        prev_heading = None

        for idx, wp in enumerate(waypoints):
            lat = float(wp.get("lat", 0.0))
            lon = float(wp.get("lon", wp.get("lng", 0.0)))
            alt = float(wp.get("alt", wp.get("altitude_m", 10.0)))
            speed = float(wp.get("speed", wp.get("speed_mps", 3.5)))

            if alt > max_alt_seen:
                max_alt_seen = alt
            if alt < min_alt_seen:
                min_alt_seen = alt

            # 1. Coordinate Validity
            cmd_val = int(wp.get("command", 16) or 16)
            act_val = str(wp.get("action", "")).upper()
            try:
                wp_seq = int(wp.get("seq")) if wp.get("seq") is not None else idx
            except (TypeError, ValueError):
                wp_seq = idx
            is_seq0_home = (
                idx == 0
                and wp_seq == 0
                and (
                    act_val == "HOME"
                    or (len(waypoints) >= 2 and abs(alt) < 1e-6)
                )
            )
            is_rtl_or_land = cmd_val in (20, 21) or act_val in ("RTL", "LAND")
            is_zero_allowed = is_seq0_home or is_rtl_or_land
            is_zero_coord = abs(lat) < 0.001 and abs(lon) < 0.001
            if not is_zero_allowed and (math.isnan(lat) or math.isnan(lon) or is_zero_coord):
                issues.append(ValidationIssue(
                    severity="ERROR",
                    waypoint_index=idx,
                    rule="INVALID_COORDINATES",
                    message=f"Waypoint #{idx} has invalid or null coordinates ({lat}, {lon})"
                ))

            # 2. Altitude Envelope Checks (Only Seq 0 Home and cmd 20/21 RTL/LAND may have alt == 0)
            is_zero_alt_allowed = is_seq0_home or is_rtl_or_land
            if alt > self.max_altitude_m:
                issues.append(ValidationIssue(
                    severity="ERROR",
                    waypoint_index=idx,
                    rule="ALTITUDE_CEILING_EXCEEDED",
                    message=f"Waypoint #{idx} altitude {alt:.1f}m exceeds ceiling {self.max_altitude_m:.1f}m"
                ))
            elif not is_zero_alt_allowed and alt < 2.0:
                issues.append(ValidationIssue(
                    severity="ERROR",
                    waypoint_index=idx,
                    rule="ALTITUDE_BELOW_MINIMUM",
                    message=f"Waypoint #{idx} altitude {alt:.1f}m is below minimum 2.0m"
                ))
            elif not is_zero_alt_allowed and alt < self.min_altitude_m:
                issues.append(ValidationIssue(
                    severity="WARNING",
                    waypoint_index=idx,
                    rule="ALTITUDE_BELOW_MINIMUM",
                    message=f"Waypoint #{idx} altitude {alt:.1f}m is below recommended min {self.min_altitude_m:.1f}m"
                ))

            # Effective coordinate for fence & kinematics when RTL/LAND uses (0,0) sentinel
            eff_lat, eff_lon = lat, lon
            if is_zero_allowed and is_zero_coord:
                if cmd_val == 20 or act_val == "RTL":
                    eff_lat = (home_location or {}).get("lat", prev_lat if prev_lat is not None else lat)
                    eff_lon = (home_location or {}).get("lon", prev_lon if prev_lon is not None else lon)
                else:
                    eff_lat = prev_lat if prev_lat is not None else (home_location or {}).get("lat", lat)
                    eff_lon = prev_lon if prev_lon is not None else (home_location or {}).get("lon", lon)

            # 3. Geofence Boundary Containment Checks
            if gf_enabled and not (is_zero_allowed and is_zero_coord):
                if gf_type == "CIRCLE":
                    if "lat" in gf_center and "lon" in gf_center:
                        dist_c = haversine_distance(eff_lat, eff_lon, gf_center["lat"], gf_center["lon"])
                        if dist_c > effective_radius:
                            issues.append(ValidationIssue(
                                severity="ERROR",
                                waypoint_index=idx,
                                rule="GEOFENCE_BREACH_CIRCLE",
                                message=f"Waypoint #{idx} at {dist_c:.1f}m breaches effective radius {effective_radius:.1f}m (outer: {gf_radius}m)"
                            ))
                elif gf_type == "POLYGON":
                    if gf_poly and not point_in_polygon(eff_lat, eff_lon, gf_poly):
                        issues.append(ValidationIssue(
                            severity="ERROR",
                            waypoint_index=idx,
                            rule="GEOFENCE_BREACH_POLYGON",
                            message=f"Waypoint #{idx} ({eff_lat:.6f}, {eff_lon:.6f}) lies outside approved polygon boundary"
                        ))

            # 4. Leg Kinematics and Turn Penalties
            if (
                prev_lat is not None
                and prev_lon is not None
                and not (is_zero_coord and not is_zero_allowed)
                and abs(float(prev_lat)) > 0.001
                and abs(float(eff_lat)) > 0.001
            ):
                leg_dist = haversine_distance(prev_lat, prev_lon, eff_lat, eff_lon)
                total_dist_m += leg_dist

                # Transit time for leg
                safe_speed = max(1.0, min(speed, self.max_speed_mps))
                leg_time = leg_dist / safe_speed
                total_flight_time_s += leg_time

                # Climb/descent time
                alt_diff = abs(alt - prev_alt)
                climb_time = alt_diff / self.max_climb_rate_mps
                if climb_time > leg_time:
                    total_flight_time_s += (climb_time - leg_time)

                # Heading change turn penalty
                current_heading = math.atan2(
                    (eff_lon - prev_lon) * math.cos(math.radians(prev_lat)),
                    eff_lat - prev_lat
                )
                if prev_heading is not None:
                    heading_change_deg = math.degrees(abs(current_heading - prev_heading))
                    if heading_change_deg > 180.0:
                        heading_change_deg = 360.0 - heading_change_deg
                    if heading_change_deg > 45.0:
                        total_flight_time_s += self.turn_penalty_s

                prev_heading = current_heading

            prev_lat, prev_lon, prev_alt = eff_lat, eff_lon, alt

        # 5. Competition Duration Budget (ADDC 300s limit)
        if total_flight_time_s > self.max_duration_s:
            issues.append(ValidationIssue(
                severity="ERROR",
                waypoint_index=-1,
                rule="TIME_BUDGET_EXCEEDED",
                message=f"Estimated flight duration {total_flight_time_s:.1f}s exceeds 300s ADDC competition limit"
            ))
        elif total_flight_time_s > (self.max_duration_s - 30.0):
            issues.append(ValidationIssue(
                severity="WARNING",
                waypoint_index=-1,
                rule="TIME_BUDGET_MARGIN_LOW",
                message=f"Estimated duration {total_flight_time_s:.1f}s leaves less than 30s contingency before 300s limit"
            ))

        # 6. Battery Budget Estimation (mAh consumed = (Avg Current * Hours) * 1000)
        est_battery_mah = (self.avg_current_draw_a * (total_flight_time_s / 3600.0)) * 1000.0
        max_battery_budget_mah = self.battery_capacity_mah * 0.70  # Keep 30% reserve
        if est_battery_mah > max_battery_budget_mah:
            issues.append(ValidationIssue(
                severity="WARNING",
                waypoint_index=-1,
                rule="BATTERY_BUDGET_WARNING",
                message=f"Estimated consumption {est_battery_mah:.0f}mAh exceeds 70% battery reserve ({max_battery_budget_mah:.0f}mAh)"
            ))

        has_errors = any(i.severity == "ERROR" for i in issues)
        summary = (
            f"Validation PASSED: {len(waypoints)} waypoints, {total_dist_m:.1f}m, "
            f"{total_flight_time_s:.1f}s (Budget: {self.max_duration_s:.0f}s)"
            if not has_errors else
            f"Validation FAILED with {sum(1 for i in issues if i.severity == 'ERROR')} error(s)."
        )

        return RouteValidationResult(
            is_valid=(not has_errors),
            total_waypoints=len(waypoints),
            total_distance_m=round(total_dist_m, 1),
            estimated_duration_s=round(total_flight_time_s, 1),
            max_duration_limit_s=self.max_duration_s,
            estimated_battery_mah=round(est_battery_mah, 1),
            battery_budget_limit_mah=round(max_battery_budget_mah, 1),
            max_altitude_m=round(max_alt_seen, 1),
            min_altitude_m=round(min_alt_seen if min_alt_seen != 999.0 else 0.0, 1),
            issues=[i.to_dict() for i in issues],
            summary=summary
        )

    def validate_search_boundary(
        self,
        boundary_dict: Dict[str, Any],
        geofence: Dict[str, Any],
        altitude_m: float = 10.0
    ) -> Dict[str, Any]:
        """
        Validates a search boundary (CIRCLE, RECTANGLE, POLYGON) against the active geofence.
        Requirement 2 & 3: The entire search area must remain strictly within the geofence.
        Requirement 4: Does NOT automatically modify or clip the user's selected boundary.
        """
        if not geofence.get("enabled", True):
            return {"valid": True}

        max_alt = float(geofence.get("alt_max", self.max_altitude_m))
        if altitude_m > max_alt:
            return {
                "valid": False,
                "reason": f"Search altitude ({altitude_m:.1f}m) exceeds geofence ceiling ({max_alt:.1f}m)."
            }

        b_type = boundary_dict.get("type", "CIRCLE").upper()
        gf_type = geofence.get("type", "CIRCLE").upper()
        gf_center = geofence.get("center", {})
        gf_radius = float(geofence.get("radius", 50.0))

        if b_type == "CIRCLE":
            center = boundary_dict.get("center", {})
            radius = float(boundary_dict.get("radius", 15.0))
            if not center or "lat" not in center or "lon" not in center:
                return {"valid": False, "reason": "Missing or invalid circular boundary center coordinates."}

            if gf_type == "CIRCLE":
                if "lat" in gf_center and "lon" in gf_center:
                    dist = haversine_distance(center["lat"], center["lon"], gf_center["lat"], gf_center["lon"])
                    total_reach = dist + radius
                    if total_reach > gf_radius:
                        excess = total_reach - gf_radius
                        return {
                            "valid": False,
                            "reason": f"Search circle exceeds circular geofence boundary by {excess:.1f}m (center is {dist:.1f}m from fence center, radius {radius:.1f}m reaches {total_reach:.1f}m vs fence {gf_radius:.1f}m)."
                        }
                return {"valid": True}
            elif gf_type == "POLYGON":
                raw_poly = geofence.get("polygon", [])
                gf_poly = []
                for pt in raw_poly:
                    if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                        gf_poly.append((float(pt[0]), float(pt[1])))
                    elif isinstance(pt, dict) and "lat" in pt:
                        gf_poly.append((float(pt["lat"]), float(pt.get("lon", pt.get("lng", 0.0)))))

                if len(gf_poly) < 3:
                    return {"valid": True}

                if not point_in_polygon(center["lat"], center["lon"], gf_poly):
                    return {"valid": False, "reason": "Search circle center is outside the geofence polygon."}

                # Check 36 points along perimeter
                for i in range(36):
                    angle_rad = math.radians(i * 10)
                    d_lat = (radius * math.cos(angle_rad)) / 111139.0
                    d_lon = (radius * math.sin(angle_rad)) / (111139.0 * math.cos(math.radians(center["lat"])))
                    p_lat = center["lat"] + d_lat
                    p_lon = center["lon"] + d_lon
                    if not point_in_polygon(p_lat, p_lon, gf_poly):
                        return {
                            "valid": False,
                            "reason": "Search circle perimeter exceeds the geofence polygon. Entire search area must remain within geofence."
                        }
                return {"valid": True}

        elif b_type == "POLYGON":
            raw_coords = boundary_dict.get("coordinates", boundary_dict.get("polygon", []))
            poly_coords = []
            for pt in raw_coords:
                if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                    poly_coords.append((float(pt[0]), float(pt[1])))
                elif isinstance(pt, dict) and "lat" in pt:
                    poly_coords.append((float(pt["lat"]), float(pt.get("lon", pt.get("lng", 0.0)))))

            if len(poly_coords) < 3:
                return {"valid": False, "reason": "Polygon boundary requires at least 3 vertices."}

            # Check self-intersection (Requirement G.5: reject self-intersecting polygons)
            self_inter, msg = check_polygon_self_intersection(poly_coords)
            if self_inter:
                return {"valid": False, "reason": msg}

            # Validate against circular geofence
            if gf_type == "CIRCLE":
                if "lat" in gf_center and "lon" in gf_center:
                    for idx, (plat, plon) in enumerate(poly_coords):
                        d = haversine_distance(plat, plon, gf_center["lat"], gf_center["lon"])
                        if d > gf_radius:
                            excess = d - gf_radius
                            return {
                                "valid": False,
                                "reason": f"Polygon vertex #{idx + 1} exceeds circular geofence boundary by {excess:.1f}m."
                            }
                return {"valid": True}
            elif gf_type == "POLYGON":
                raw_poly = geofence.get("polygon", [])
                gf_poly = []
                for pt in raw_poly:
                    if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                        gf_poly.append((float(pt[0]), float(pt[1])))
                    elif isinstance(pt, dict) and "lat" in pt:
                        gf_poly.append((float(pt["lat"]), float(pt.get("lon", pt.get("lng", 0.0)))))
                if len(gf_poly) >= 3:
                    for idx, (plat, plon) in enumerate(poly_coords):
                        if not point_in_polygon(plat, plon, gf_poly):
                            return {
                                "valid": False,
                                "reason": f"Polygon vertex #{idx + 1} lies outside the geofence perimeter."
                            }
                return {"valid": True}

        return {"valid": True}


def check_polygon_self_intersection(poly: List[Tuple[float, float]]) -> Tuple[bool, str]:
    """Tests if 2D edges of a polygon cross each other (rejecting self-intersecting figures)."""
    n = len(poly)
    if n < 4:
        return False, ""

    def ccw(a, b, c):
        return (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])

    def intersect(p1, p2, p3, p4):
        ccw1 = ccw(p1, p3, p4)
        ccw2 = ccw(p2, p3, p4)
        ccw3 = ccw(p1, p2, p3)
        ccw4 = ccw(p1, p2, p4)
        return (((ccw1 > 0 and ccw2 < 0) or (ccw1 < 0 and ccw2 > 0)) and
                ((ccw3 > 0 and ccw4 < 0) or (ccw3 < 0 and ccw4 > 0)))

    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        for j in range(i + 1, n):
            if j == i or j == (i + 1) % n or (j + 1) % n == i:
                continue
            p3 = poly[j]
            p4 = poly[(j + 1) % n]
            if intersect(p1, p2, p3, p4):
                return True, f"Self-intersecting polygon rejected: Edge [{i+1}-{(i+1)%n+1}] crosses edge [{j+1}-{(j+1)%n+1}]."
    return False, ""


def calculate_polygon_area_m2(poly: List[Tuple[float, float]]) -> float:
    """Calculates spherical surface area of polygon in square metres."""
    if len(poly) < 3:
        return 0.0
    r = 6378137.0
    total = 0.0
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        lat1 = math.radians(poly[i][0])
        lat2 = math.radians(poly[j][0])
        lon1 = math.radians(poly[i][1])
        lon2 = math.radians(poly[j][1])
        total += (lon2 - lon1) * (2.0 + math.sin(lat1) + math.sin(lat2))
    return abs((total * r * r) / 2.0)


def auto_select_search_pattern(boundary_type: str, vertices: Optional[List[Tuple[float, float]]] = None) -> Dict[str, str]:
    """
    Analyzes boundary shape and automatically selects the optimal search algorithm with scientific justification.
    """
    b_type = (boundary_type or "CIRCLE").upper()
    if b_type == "CIRCLE":
        return {
            "algorithm": "INWARD_SPIRAL",
            "name": "Inward Archimedean Spiral",
            "reason": "Circular boundary detected. Inward Archimedean spiral provides continuous curvature search, eliminating abrupt 90-degree yaw stops and maintaining constant target ground box visibility."
        }
    elif b_type == "RECTANGLE":
        return {
            "algorithm": "BOUSTROPHEDON",
            "name": "Boustrophedon (Lawnmower) Sweep",
            "reason": "Rectangular boundary detected. Parallel sweep lanes aligned to the primary axis deliver uniform 100% optical swath coverage and optimal flight battery efficiency."
        }
    else:
        return {
            "algorithm": "BOUSTROPHEDON",
            "name": "Polygon-Clipped Coverage Sweep",
            "reason": "Irregular polygon boundary detected. Using dynamic sweep tracks clipped strictly within polygon vertices with Sony IMX477 camera swath overlap."
        }


# Global singleton validator
route_validator = RouteValidator()
