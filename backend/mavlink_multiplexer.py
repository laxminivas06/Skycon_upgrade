"""
SKYCON System — Official PyMAVLink v2 Multiplexer, EEPROM Verifier & Local Flight Executor
Dedicated Raspberry Pi 4 Model B <-> Pixhawk 2.4.8 Autopilot Interface (ArduCopter 4.x)

Architecture:
1. Official `pymavlink` (`ardupilotmega` dialect, MAVLink20=1) replacing all custom framing/CRC tables.
2. Strict Single-Reader I/O:
   - Single dedicated `_rx_loop` thread calls `master.recv_match()`.
   - Thread-safe `_tx_lock` guards all `master.mav.*_send()` calls.
   - Protocol router queues (`_mission_rx_queue`, `_ack_rx_queue`) isolate handshakes from telemetry.
3. Mandatory EEPROM Read-Back Verification on every mission upload (`MISSION_REQUEST_LIST` + item checks).
4. Local Onboard Atomic Executor (`execute_verified_mission`) running `GUIDED -> ARM -> TAKEOFF ->
   10 Hz climb monitor -> SET_CURRENT(first_wp_seq) -> AUTO` with instant `abort_event` and RC override guards.
"""

from __future__ import annotations

import os

os.environ["MAVLINK20"] = "1"

import collections
import glob
import logging
import math
import queue
import threading
import time
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple

from pymavlink import mavutil
mavutil.set_dialect("ardupilotmega")
from pymavlink.dialects.v20 import ardupilotmega as apm

from backend.settings import settings

try:
    from .telemetry_sync import TelemetrySyncBuffer
except (ImportError, ValueError):
    from backend.telemetry_sync import TelemetrySyncBuffer  # type: ignore

logger = logging.getLogger("MAVLinkMultiplexer")


# -----------------------------------------------------------------------------
# Connection & Command Enums
# -----------------------------------------------------------------------------

class ConnectionState(str, Enum):
    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
    HEARTBEAT_RECEIVED = "HEARTBEAT_RECEIVED"
    TELEMETRY_ACTIVE = "TELEMETRY_ACTIVE"
    DEGRADED = "DEGRADED"
    RECONNECTING = "RECONNECTING"
    ERROR = "ERROR"
    SIMULATION = "SIMULATION"


class CommandStatus(str, Enum):
    REQUEST_RECEIVED = "REQUEST_RECEIVED"
    COMMAND_TRANSMITTED = "COMMAND_TRANSMITTED"
    COMMAND_ACKNOWLEDGED = "COMMAND_ACKNOWLEDGED"
    STATE_CONFIRMED = "STATE_CONFIRMED"
    COMMAND_REJECTED = "COMMAND_REJECTED"
    COMMAND_TIMEOUT = "COMMAND_TIMEOUT"


# -----------------------------------------------------------------------------
# ArduCopter 4.x Custom Flight Modes & Result Codes (Backed by mavutil)
# -----------------------------------------------------------------------------

COPTER_MODES: Dict[int, str] = {
    int(k): str(v) for k, v in getattr(mavutil, "mode_mapping_acm", {}).items()
}
if not COPTER_MODES:
    COPTER_MODES = {
        0: "STABILIZE",
        1: "ACRO",
        2: "ALT_HOLD",
        3: "AUTO",
        4: "GUIDED",
        5: "LOITER",
        6: "RTL",
        7: "CIRCLE",
        9: "LAND",
        16: "POSHOLD",
        17: "BRAKE",
    }

MODE_NAME_TO_INT: Dict[str, int] = {v: k for k, v in COPTER_MODES.items()}

VERIFIED_GCS_MODES: List[str] = [
    "STABILIZE", "ALT_HOLD", "LOITER", "GUIDED", "AUTO", "RTL", "LAND", "POSHOLD", "BRAKE"
]

MAV_RESULT: Dict[int, str] = {
    0: "MAV_RESULT_ACCEPTED",
    1: "MAV_RESULT_TEMPORARILY_REJECTED",
    2: "MAV_RESULT_DENIED",
    3: "MAV_RESULT_UNSUPPORTED",
    4: "MAV_RESULT_FAILED",
    5: "MAV_RESULT_IN_PROGRESS",
    6: "MAV_RESULT_CANCELLED",
}

MAV_MISSION_RESULT: Dict[int, str] = {
    0: "MAV_MISSION_ACCEPTED",
    1: "MAV_MISSION_ERROR",
    2: "MAV_MISSION_UNSUPPORTED_FRAME",
    3: "MAV_MISSION_UNSUPPORTED",
    4: "MAV_MISSION_NO_SPACE",
    5: "MAV_MISSION_INVALID",
    6: "MAV_MISSION_INVALID_PARAM1",
    7: "MAV_MISSION_INVALID_PARAM2",
    8: "MAV_MISSION_INVALID_PARAM3",
    9: "MAV_MISSION_INVALID_PARAM4",
    10: "MAV_MISSION_INVALID_PARAM5_X",
    11: "MAV_MISSION_INVALID_PARAM6_Y",
    12: "MAV_MISSION_INVALID_PARAM7",
    13: "MAV_MISSION_INVALID_SEQUENCE",
    14: "MAV_MISSION_DENIED",
}

MAV_CMD_SET_MESSAGE_INTERVAL = getattr(mavutil.mavlink, "MAV_CMD_SET_MESSAGE_INTERVAL", 511)
_NETWORK_PREFIXES = ("udp:", "udpin:", "udpout:", "tcp:", "tcpin:", "udpcast:")


def _is_network_port(port: str) -> bool:
    p = str(port or "").strip().lower()
    return p.startswith(_NETWORK_PREFIXES)


def _decode_statustext(raw_text: Any) -> str:
    if isinstance(raw_text, (bytes, bytearray)):
        return raw_text.split(b"\x00", 1)[0].decode("ascii", errors="ignore").strip()
    return str(raw_text or "").replace("\x00", "").strip()


# -----------------------------------------------------------------------------
# Main MAVLink Multiplexer Class
# -----------------------------------------------------------------------------

class MavlinkMultiplexer:
    """
    Official PyMAVLink v2 Multiplexer managing real-time communication between
    Raspberry Pi 4 Model B and Pixhawk 2.4.8 autopilot (ArduCopter 4.x).
    """

    def __init__(
        self,
        port: Optional[str] = None,
        baud: Optional[int] = None,
        master_factory: Optional[Callable[[str, int], Any]] = None,
    ):
        env_sim = os.environ.get("SKYCON_SIM", "False").lower() in ("true", "1", "yes")
        env_sitl = os.environ.get("SKYCON_SITL_URL", "udp:127.0.0.1:14550").strip()
        env_port = os.environ.get("SKYCON_MAVLINK_PORT", "").strip()
        env_baud = os.environ.get("SKYCON_MAVLINK_BAUD", "").strip()
        self.sim_mode: bool = env_sim
        if port is not None:
            self.port: str = port
        elif env_sim and not env_port:
            self.port = env_sitl
        else:
            self.port = env_port or "/dev/serial0"
        self.baud: int = int(baud if baud is not None else (int(env_baud) if env_baud else 57600))
        self.candidate_bauds: List[int] = [921600, 115200, 57600]
        self._master_factory = master_factory
        self.link_loss_timeout_s: float = float(os.environ.get("SKYCON_LINK_LOSS_TIMEOUT_S", "3.0"))
        self._connected_at: float = 0.0

        self.system_id: int = 255     # GCS system ID
        self.component_id: int = 190  # Companion / GCS component ID
        self.target_system: int = 1   # Pixhawk autopilot ID
        self.target_component: int = 1

        self.connection_state = ConnectionState.DISCONNECTED
        self.is_connected: bool = False
        self.is_simulation: bool = False
        self.last_heartbeat_time: float = 0.0
        self.last_packet_time: float = 0.0
        self.last_telemetry_time: float = 0.0
        self.packets_received_total: int = 0
        self.packets_sent_total: int = 0
        self.crc_errors_total: int = 0
        self.reconnect_count: int = 0

        # Active verified Pixhawk EEPROM mission state
        self.active_mission: Optional[Dict[str, Any]] = None

        # Monotonic-timestamped telemetry interpolation buffer & message rate stats
        self.sync_buffer = TelemetrySyncBuffer(capacity=100)
        self._msg_rx_times: Dict[str, collections.deque] = {}
        self._blackbox: Optional[Any] = None

        # Statustext rolling deque (last 50 entries)
        self._statustext_deque: collections.deque = collections.deque(maxlen=50)

        # Thread synchronization primitives
        self._tx_lock = threading.Lock()
        self._state_lock = threading.RLock()
        self._lock = self._state_lock  # Backward-compat alias for server/autopilot callers
        self._mission_op_lock = threading.Lock()

        # Protocol router queues populated strictly by the single dedicated _rx_loop thread
        self._mission_rx_queue: queue.Queue = queue.Queue(maxsize=256)
        self._ack_rx_queue: queue.Queue = queue.Queue(maxsize=128)

        # Thread-safe COMMAND_ACK mailbox fed by _rx_loop via _ack_rx_queue
        self._ack_cond = threading.Condition()
        self._ack_mailbox: Dict[int, Dict[str, Any]] = {}

        # Offline pymavlink encoder for standalone packet helpers
        self._offline_mav = apm.MAVLink(None, srcSystem=self.system_id, srcComponent=self.component_id)

        # Live telemetry state
        self.telemetry: Dict[str, Any] = {
            "connection_state": ConnectionState.DISCONNECTED.value,
            "connected": False,
            "flight_mode": "DISCONNECTED",
            "mode": "DISCONNECTED",
            "custom_mode": 0,
            "armed": False,
            "system_status": "UNINIT",
            "is_in_air": False,
            "is_landed": True,

            # Position
            "lat": 13.0827,
            "lon": 80.2707,
            "alt": 0.0,
            "alt_amsl": 0.0,
            "relative_alt": 0.0,
            "altitude_m": 0.0,
            "relative_altitude_m": 0.0,
            "home_lat": 13.0827,
            "home_lon": 80.2707,
            "home_alt": 0.0,
            "vx": 0.0,
            "vy": 0.0,
            "vz": 0.0,
            "ground_speed": 0.0,
            "groundspeed": 0.0,
            "airspeed": 0.0,
            "climb_rate": 0.0,
            "climb": 0.0,
            "throttle": 0,
            "heading": 0.0,
            "roll": 0.0,
            "pitch": 0.0,
            "yaw": 0.0,

            # Battery
            "voltage_battery": 0.0,
            "current_battery": 0.0,
            "battery_remaining": -1,
            "battery_consumed_mah": 0.0,

            # GPS
            "gps_fix_type": 0,
            "fix_type": 0,
            "satellites": 0,
            "satellites_visible": 0,
            "hdop": 99.9,
            "lat_lon_valid": False,
            "gps_age_s": 999.0,

            # RC Link
            "rc_connected": False,
            "rc_channels": [1500] * 8,
            "rc_override_active": False,
            "rc_rssi": 0,
            "rc_failsafe": False,

            # Health & Diagnostics
            "ekf_healthy": False,
            "imu_status": "UNKNOWN",
            "compass_status": "UNKNOWN",
            "prearm_status": "DISCONNECTED",
            "prearm_errors": [],
            "failsafe_flags": [],
            "last_statustext": "",
            "statustext_history": [],
            "statustext_log": [],
            "heartbeat_age_s": 999.0,
            "telemetry_age_s": 999.0,
            "heartbeat_rate_hz": 0.0,
            "packets_received_total": 0,
            "packets_sent_total": 0,
            "crc_errors_total": 0,
            "reconnect_count": 0,

            # Mission Protocol & Waypoint Tracking
            "current_mission_seq": 0,
            "current_wp_seq": 0,
            "last_reached_wp_seq": -1,
            "mission_items_count": 0,
            "active_upload_id": None,
        }

        # Subscribers & Hooks
        self._subscribers: List[Callable[[Dict[str, Any]], None]] = []
        self._raw_subscribers: List[Callable[[bytes], None]] = []
        self._override_callbacks: List[Callable[[Dict[str, Any]], None]] = []

        # Mission Transfer & Parameter State
        self._uploaded_waypoints: List[Dict[str, Any]] = []
        self._parameters: Dict[str, float] = {}
        self._pending_params: Dict[str, threading.Event] = {}

        # Connection / Worker Threads
        self._master: Optional[Any] = None
        self._running: bool = False
        self._worker_thread: Optional[threading.Thread] = None
        self._rx_thread: Optional[threading.Thread] = None

        # Bounded Telemetry History (max 500 snapshots)
        self._telemetry_history: List[Dict[str, Any]] = []
        self._history_max_len: int = 500

    @property
    def _serial_conn(self) -> Optional[Any]:
        """Backward-compatible property returning the active pymavlink master."""
        return self._master

    @_serial_conn.setter
    def _serial_conn(self, value: Optional[Any]) -> None:
        self._master = value

    # -------------------------------------------------------------------------
    # Lifecycle Management
    # -------------------------------------------------------------------------

    def start(self) -> None:
        """Starts the connection manager & single dedicated pymavlink RX loop."""
        if self._running:
            return
        self._running = True
        self._worker_thread = threading.Thread(
            target=self._connection_manager_loop, daemon=True, name="MAVLinkConnMgr"
        )
        self._worker_thread.start()

    def stop(self) -> None:
        """Cleanly stops workers and closes the pymavlink connection."""
        self._running = False
        if self._master is not None:
            try:
                self._master.close()
            except Exception:
                pass
            self._master = None
        if self._rx_thread and self._rx_thread.is_alive() and threading.current_thread() is not self._rx_thread:
            self._rx_thread.join(timeout=1.0)
        if self._worker_thread and self._worker_thread.is_alive() and threading.current_thread() is not self._worker_thread:
            self._worker_thread.join(timeout=1.0)
        with self._state_lock:
            self.connection_state = ConnectionState.DISCONNECTED
            self.is_connected = False
            self.telemetry["connected"] = False
            self.telemetry["connection_state"] = ConnectionState.DISCONNECTED.value

    def attach_master(
        self,
        master: Any,
        target_system: int = 1,
        target_component: int = 1,
        start_rx: bool = True,
    ) -> None:
        """
        Attaches an already opened pymavlink master (used by SITL or Fake Pixhawk harness)
        and launches the single dedicated `_rx_loop` reader thread.
        """
        with self._state_lock:
            self._master = master
            self.target_system = int(target_system)
            self.target_component = int(target_component)
            self.is_connected = True
            self.is_simulation = False
            self.connection_state = ConnectionState.CONNECTED
            now = time.time()
            self.last_heartbeat_time = now
            self.last_telemetry_time = now
            self.telemetry["connected"] = True
            self.telemetry["pixhawkConnected"] = True
            self.telemetry["connection_state"] = ConnectionState.CONNECTED.value
        if start_rx:
            self._running = True
            if self._rx_thread is None or not self._rx_thread.is_alive():
                self._rx_thread = threading.Thread(
                    target=self._rx_loop, daemon=True, name="PyMAVLinkRX"
                )
                self._rx_thread.start()

    def subscribe(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        with self._state_lock:
            self._subscribers.append(callback)

    def subscribe_raw(self, callback: Callable[[bytes], None]) -> None:
        with self._state_lock:
            self._raw_subscribers.append(callback)

    def subscribe_manual_override(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        with self._state_lock:
            self._override_callbacks.append(callback)

    # -------------------------------------------------------------------------
    # Telemetry Accessors & State
    # -------------------------------------------------------------------------

    def get_telemetry(self) -> Dict[str, Any]:
        """Returns snapshot of current telemetry state with evaluated freshness."""
        with self._state_lock:
            telem = dict(self.telemetry)
            now = time.time()
            hb_age = round(max(0.0, now - self.last_heartbeat_time), 2) if self.last_heartbeat_time > 0 else 999.0
            telem_age = round(max(0.0, now - self.last_telemetry_time), 2) if self.last_telemetry_time > 0 else 999.0

            telem["heartbeat_age_s"] = hb_age
            telem["telemetry_age_s"] = telem_age
            telem["heartbeat_rate_hz"] = round(1.0 / hb_age, 2) if 0 < hb_age < 5.0 else 0.0

            if self.is_connected and not self.is_simulation:
                if hb_age > 5.0:
                    self.connection_state = ConnectionState.DISCONNECTED
                elif hb_age > 2.5:
                    self.connection_state = ConnectionState.DEGRADED
                elif self.last_telemetry_time > 0 and telem_age < 2.0:
                    self.connection_state = ConnectionState.TELEMETRY_ACTIVE
                elif self.last_heartbeat_time > 0:
                    self.connection_state = ConnectionState.HEARTBEAT_RECEIVED

            is_live = bool(self.is_connected and (self.is_simulation or hb_age <= 5.0))
            telem["connected"] = is_live
            telem["pixhawkConnected"] = is_live
            self.telemetry["connected"] = is_live
            self.telemetry["pixhawkConnected"] = is_live

            telem["connection_state"] = self.connection_state.value
            telem["mode"] = telem.get("flight_mode", "DISCONNECTED")
            telem["altitude_m"] = telem.get("relative_alt", 0.0)
            telem["relative_altitude_m"] = telem.get("relative_alt", 0.0)
            telem["statustext_log"] = list(self._statustext_deque)[-15:]
            telem["active_upload_id"] = (self.active_mission or {}).get("upload_id")
            return telem

    def get_state(self) -> Dict[str, Any]:
        """Returns MAVLink state including connection metadata and telemetry."""
        with self._state_lock:
            state = self.get_telemetry()
            state["port"] = self.port
            state["baud"] = self.baud
            state["is_mock"] = self.is_simulation
            state["packets_received_total"] = self.packets_received_total
            state["packets_sent_total"] = self.packets_sent_total
            state["crc_errors_total"] = self.crc_errors_total
            state["reconnect_count"] = self.reconnect_count
            state["sim_mode"] = self.sim_mode
            state["msg_rates_hz"] = self.get_message_rate_stats()
            state["active_mission"] = dict(self.active_mission) if self.active_mission else None
            return state

    def enable_sim(self, sitl_url: str = "udp:127.0.0.1:14550") -> None:
        """Configures multiplexer to connect to ArduPilot SITL instead of serial UART."""
        self.sim_mode = True
        self.port = sitl_url

    def attach_blackbox(self, blackbox: Optional[Any]) -> None:
        """Attaches or detaches a BlackboxLogger for automatic .tlog + 10 Hz CSV capture."""
        self._blackbox = blackbox

    def interpolate_telemetry(self, monotonic_ts: Optional[float] = None) -> Dict[str, Any]:
        """Interpolates vehicle attitude & position to a camera frame monotonic timestamp."""
        ts = time.monotonic() if monotonic_ts is None else float(monotonic_ts)
        return self.sync_buffer.interpolate(ts)

    def get_message_rate_stats(self, window_s: float = 3.0) -> Dict[str, float]:
        """Returns per-message RX rates (Hz) over the trailing time window."""
        now_mono = time.monotonic()
        cutoff = now_mono - max(0.5, float(window_s))
        rates: Dict[str, float] = {}
        with self._state_lock:
            for mtype, dq in self._msg_rx_times.items():
                while dq and dq[0] < cutoff:
                    dq.popleft()
                if dq:
                    rates[mtype] = round(len(dq) / max(0.5, float(window_s)), 2)
        return rates

    def get_telemetry_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self._state_lock:
            return list(self._telemetry_history[-limit:])

    def _record_telemetry_history(self, snapshot: Dict[str, Any]) -> None:
        with self._state_lock:
            self._telemetry_history.append(
                {
                    "timestamp": time.time(),
                    "lat": snapshot.get("lat"),
                    "lon": snapshot.get("lon"),
                    "relative_alt": snapshot.get("relative_alt"),
                    "flight_mode": snapshot.get("flight_mode"),
                    "armed": snapshot.get("armed"),
                    "voltage_battery": snapshot.get("voltage_battery"),
                    "ground_speed": snapshot.get("ground_speed"),
                }
            )
            if len(self._telemetry_history) > self._history_max_len:
                self._telemetry_history = self._telemetry_history[-self._history_max_len :]

    # -------------------------------------------------------------------------
    # Connection Probing & Dedicated Single-Reader RX Thread
    # -------------------------------------------------------------------------

    def _open_mavlink_master(self, port: str, baud: int) -> Any:
        if self._master_factory is not None:
            return self._master_factory(port, baud)
        return mavutil.mavlink_connection(
            port,
            baud=baud,
            source_system=self.system_id,
            source_component=self.component_id,
            dialect="ardupilotmega",
            autoreconnect=False,
        )

    def _connection_manager_loop(self) -> None:
        """Connects to SITL/UDP/TCP or hardware UART ports via pymavlink; falls back to sim on dev PC."""
        is_pi = settings.IS_RASPBERRY_PI or os.environ.get("SKYCON_IS_PI", "False").lower() in ("true", "1")

        while self._running:
            self.connection_state = ConnectionState.CONNECTING
            self.telemetry["connection_state"] = ConnectionState.CONNECTING.value

            connected_master = None
            connected_port = self.port
            connected_baud = self.baud

            if _is_network_port(self.port):
                try:
                    logger.info(f"Connecting PyMAVLink network endpoint {self.port}...")
                    m = self._open_mavlink_master(self.port, self.baud)
                    m.mav.heartbeat_send(
                        mavutil.mavlink.MAV_TYPE_GCS,
                        mavutil.mavlink.MAV_AUTOPILOT_INVALID,
                        0,
                        0,
                        mavutil.mavlink.MAV_STATE_ACTIVE,
                    )
                    hb = m.wait_heartbeat(timeout=3.0)
                    if hb is not None:
                        connected_master = m
                        connected_port = self.port
                    else:
                        m.close()
                except Exception as exc:
                    logger.debug(f"Network MAVLink probe error on {self.port}: {exc}")
            else:
                try:
                    import serial  # noqa: F401
                    has_pyserial = True
                except ImportError:
                    has_pyserial = False

                if not has_pyserial:
                    logger.info("pyserial not installed on host. Activating realistic MAVLink Simulator.")
                    self._start_simulation()
                    return

                candidate_ports = []
                if self.port:
                    candidate_ports.append(self.port)
                candidate_ports.extend(["/dev/serial0", "/dev/ttyAMA0"])
                candidate_ports.extend(glob.glob("/dev/ttyACM*"))
                candidate_ports.extend(glob.glob("/dev/ttyUSB*"))
                candidate_ports.append("/dev/ttyS0")

                seen = set()
                ordered_ports = [
                    p for p in candidate_ports if not (p in seen or seen.add(p)) and os.path.exists(p)
                ]

                ordered_bauds = [self.baud] + [b for b in [57600, 115200, 921600] if b != self.baud]

                for p in ordered_ports:
                    for b in ordered_bauds:
                        if not self._running:
                            return
                        try:
                            logger.info(f"Probing PyMAVLink on {p} @ {b} baud...")
                            m = self._open_mavlink_master(p, b)
                            m.mav.heartbeat_send(
                                mavutil.mavlink.MAV_TYPE_GCS,
                                mavutil.mavlink.MAV_AUTOPILOT_INVALID,
                                0,
                                0,
                                mavutil.mavlink.MAV_STATE_ACTIVE,
                            )
                            hb = m.wait_heartbeat(timeout=2.5)
                            if hb is not None:
                                connected_master = m
                                connected_port = p
                                connected_baud = b
                                break
                            m.close()
                        except Exception as probe_err:
                            logger.debug(f"PyMAVLink probe error on {p} @ {b}: {probe_err}")
                    if connected_master is not None:
                        break

            if connected_master is None:
                if _is_network_port(self.port) or self.sim_mode:
                    with self._state_lock:
                        self.is_connected = False
                        self.is_simulation = False
                        self.connection_state = ConnectionState.RECONNECTING if self.reconnect_count > 0 else ConnectionState.DISCONNECTED
                        self.telemetry["connected"] = False
                        self.telemetry["connection_state"] = self.connection_state.value
                    time.sleep(0.5)
                    continue
                if is_pi or os.environ.get("DISABLE_SIMULATION", "False").lower() in ("true", "1"):
                    logger.warning(
                        "No physical Pixhawk detected on companion Pi. Retrying scan in 3.0s (Simulation disabled)..."
                    )
                    with self._state_lock:
                        self.is_connected = False
                        self.is_simulation = False
                        self.connection_state = ConnectionState.DISCONNECTED
                        self.telemetry["connected"] = False
                        self.telemetry["connection_state"] = ConnectionState.DISCONNECTED.value
                    time.sleep(3.0)
                    continue
                logger.info("No physical Pixhawk detected. Entering high-fidelity Simulation mode.")
                self._start_simulation()
                return

            with self._state_lock:
                self._master = connected_master
                self.port = connected_port
                self.baud = connected_baud
                self.target_system = getattr(connected_master, "target_system", 1) or 1
                self.target_component = getattr(connected_master, "target_component", 1) or 1
                self.is_connected = True
                self.is_simulation = False
                now = time.time()
                self._connected_at = now
                self.last_heartbeat_time = now
                self.last_telemetry_time = now
                self.last_packet_time = now
                self.connection_state = ConnectionState.CONNECTED
                self.telemetry["connected"] = True
                self.telemetry["pixhawkConnected"] = True
                self.telemetry["connection_state"] = ConnectionState.CONNECTED.value

            logger.info(
                f"Confirmed Pixhawk PyMAVLink link on {self.port} @ {self.baud} baud "
                f"(sys={self.target_system}, comp={self.target_component})"
            )
            self._request_telemetry_streams()

            # Run single dedicated RX loop synchronously in this worker while connected
            self._rx_loop(send_periodic_heartbeat=True)
            if self._running:
                self.reconnect_count += 1
                self.telemetry["reconnect_count"] = self.reconnect_count
                time.sleep(0.25)

    def _rx_loop(self, send_periodic_heartbeat: bool = False) -> None:
        """
        Single dedicated reader thread calling `master.recv_match(blocking=True, timeout=0.2)`.
        Updates telemetry under `_state_lock` and routes protocol messages to queues.
        """
        last_hb_sent = 0.0
        while self._running and self._master is not None and not self.is_simulation:
            master = self._master
            if master is None:
                break

            if send_periodic_heartbeat:
                now = time.time()
                if now - last_hb_sent >= 1.0:
                    self.send_heartbeat()
                    last_hb_sent = now

            try:
                msg = master.recv_match(blocking=True, timeout=0.2)
            except Exception as exc:
                err_str = str(exc).lower()
                if "readiness to read" in err_str or "temporarily unavailable" in err_str:
                    time.sleep(0.02)
                    continue
                logger.error(f"PyMAVLink RX stream error on {self.port}: {exc}")
                with self._state_lock:
                    self.connection_state = ConnectionState.ERROR
                    self.is_connected = False
                    self.telemetry["connected"] = False
                try:
                    master.close()
                except Exception:
                    pass
                self._master = None
                break

            if msg is None:
                now_silence = time.time()
                if (
                    self.link_loss_timeout_s > 0
                    and self.last_packet_time > 0
                    and (now_silence - self.last_packet_time) > self.link_loss_timeout_s
                ):
                    logger.warning(
                        f"PyMAVLink silence > {self.link_loss_timeout_s:.1f}s on {self.port}; closing for reconnect."
                    )
                    with self._state_lock:
                        self.connection_state = ConnectionState.RECONNECTING
                        self.is_connected = False
                        self.telemetry["connected"] = False
                        self.telemetry["connection_state"] = ConnectionState.RECONNECTING.value
                    try:
                        master.close()
                    except Exception:
                        pass
                    self._master = None
                    break
                continue

            raw_bytes = None
            if self._raw_subscribers or self._blackbox is not None:
                try:
                    buf = msg.get_msgbuf()
                    if buf:
                        raw_bytes = bytes(buf)
                except Exception:
                    raw_bytes = None

            if raw_bytes and self._blackbox is not None:
                try:
                    self._blackbox.log_tlog(raw_bytes)
                except Exception:
                    pass

            # Forward raw MAVLink bytes to any raw subscribers
            if raw_bytes and self._raw_subscribers:
                for sub in list(self._raw_subscribers):
                    try:
                        sub(raw_bytes)
                    except Exception:
                        pass

            if msg.get_type() == "BAD_DATA":
                self.crc_errors_total += 1
                self.telemetry["crc_errors_total"] = self.crc_errors_total
                continue

            self._handle_mavlink_msg(msg)

    def _handle_mavlink_msg(self, msg: Any) -> None:
        """Processes a single decoded pymavlink message from the dedicated RX thread."""
        mtype = msg.get_type()
        now = time.time()
        mono_now = time.monotonic()
        self.last_packet_time = now
        self.packets_received_total += 1

        notify_telemetry = False
        override_payload: Optional[Dict[str, Any]] = None

        with self._state_lock:
            dq = self._msg_rx_times.get(mtype)
            if dq is None:
                dq = collections.deque(maxlen=60)
                self._msg_rx_times[mtype] = dq
            dq.append(mono_now)
            self.telemetry["packets_received_total"] = self.packets_received_total

            if mtype == "HEARTBEAT":
                # Ignore GCS heartbeats echoed back on shared buses
                if getattr(msg, "type", 0) != mavutil.mavlink.MAV_TYPE_GCS:
                    custom_mode = int(getattr(msg, "custom_mode", 0))
                    base_mode = int(getattr(msg, "base_mode", 0))
                    sys_status = int(getattr(msg, "system_status", 0))
                    mode_name = COPTER_MODES.get(custom_mode, f"UNKNOWN_{custom_mode}")
                    self.last_heartbeat_time = now
                    self.is_connected = True
                    self.telemetry["connected"] = True
                    self.telemetry["pixhawkConnected"] = True
                    self.telemetry["custom_mode"] = custom_mode
                    self.telemetry["flight_mode"] = mode_name
                    self.telemetry["mode"] = mode_name
                    self.telemetry["armed"] = bool(
                        base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
                    )
                    self.telemetry["system_status"] = f"STATUS_{sys_status}"
                    if not self.is_simulation:
                        self.connection_state = (
                            ConnectionState.TELEMETRY_ACTIVE
                            if self.last_telemetry_time > 0
                            else ConnectionState.HEARTBEAT_RECEIVED
                        )
                    self.sync_buffer.update_heartbeat(custom_mode, self.telemetry["armed"])
                    notify_telemetry = True

            elif mtype == "GLOBAL_POSITION_INT":
                lat = float(msg.lat) / 1e7
                lon = float(msg.lon) / 1e7
                alt_amsl = round(float(msg.alt) / 1000.0, 2)
                rel_alt = round(float(msg.relative_alt) / 1000.0, 2)
                vx = float(msg.vx) / 100.0
                vy = float(msg.vy) / 100.0
                vz = float(msg.vz) / 100.0
                hdg = getattr(msg, "hdg", 65535)

                self.telemetry["lat"] = lat
                self.telemetry["lon"] = lon
                self.telemetry["alt_amsl"] = alt_amsl
                self.telemetry["alt"] = alt_amsl
                self.telemetry["relative_alt"] = rel_alt
                self.telemetry["altitude_m"] = rel_alt
                self.telemetry["relative_altitude_m"] = rel_alt
                self.telemetry["vx"] = round(vx, 2)
                self.telemetry["vy"] = round(vy, 2)
                self.telemetry["vz"] = round(vz, 2)
                gs = round(math.hypot(vx, vy), 2)
                self.telemetry["ground_speed"] = gs
                self.telemetry["groundspeed"] = gs
                self.telemetry["climb_rate"] = round(-vz, 2)
                self.telemetry["is_in_air"] = rel_alt > 0.3
                self.telemetry["is_landed"] = rel_alt <= 0.3
                if hdg != 65535:
                    self.telemetry["heading"] = round(float(hdg) / 100.0, 2)
                t_boot_ms = int(getattr(msg, "time_boot_ms", 0))
                self.sync_buffer.update_global_position(
                    lat_deg=lat,
                    lon_deg=lon,
                    alt_agl_m=rel_alt,
                    alt_msl_m=alt_amsl,
                    vx_mps=vx,
                    vy_mps=vy,
                    vz_mps=vz,
                    hdg_deg=float(self.telemetry.get("heading", 0.0)),
                    time_boot_ms=t_boot_ms,
                )
                self.last_telemetry_time = now
                if not self.is_simulation:
                    self.connection_state = ConnectionState.TELEMETRY_ACTIVE
                notify_telemetry = True

            elif mtype == "GPS_RAW_INT":
                fix_type = int(msg.fix_type)
                sats = int(msg.satellites_visible)
                eph = int(msg.eph)
                hdop = round(eph / 100.0, 2) if eph != 65535 else 99.9
                lat = float(msg.lat) / 1e7
                lon = float(msg.lon) / 1e7
                self.telemetry["gps_fix_type"] = fix_type
                self.telemetry["fix_type"] = fix_type
                self.telemetry["satellites"] = sats
                self.telemetry["satellites_visible"] = sats
                self.telemetry["hdop"] = hdop
                if abs(msg.lat) > 1000 and abs(msg.lon) > 1000:
                    self.telemetry["lat"] = lat
                    self.telemetry["lon"] = lon
                    self.telemetry["lat_lon_valid"] = True
                else:
                    self.telemetry["lat_lon_valid"] = False
                self.telemetry["gps_age_s"] = 0.0
                self.telemetry["ekf_healthy"] = bool(fix_type >= 3 and sats >= 8 and hdop <= 2.0)
                self.last_telemetry_time = now
                notify_telemetry = True

            elif mtype == "VFR_HUD":
                gs = round(float(msg.groundspeed), 2)
                asp = round(float(msg.airspeed), 2)
                climb = round(float(msg.climb), 2)
                self.telemetry["groundspeed"] = gs
                self.telemetry["ground_speed"] = gs
                self.telemetry["airspeed"] = asp
                self.telemetry["climb"] = climb
                self.telemetry["climb_rate"] = climb
                self.telemetry["throttle"] = int(msg.throttle)
                self.telemetry["heading"] = int(msg.heading)
                self.telemetry["alt_msl"] = round(float(msg.alt), 2)
                self.last_telemetry_time = now
                notify_telemetry = True

            elif mtype == "ATTITUDE":
                roll_rad = float(msg.roll)
                pitch_rad = float(msg.pitch)
                yaw_rad = float(msg.yaw)
                self.telemetry["roll"] = round(math.degrees(roll_rad), 2)
                self.telemetry["pitch"] = round(math.degrees(pitch_rad), 2)
                self.telemetry["yaw"] = round(math.degrees(yaw_rad) % 360.0, 2)
                t_boot_ms = int(getattr(msg, "time_boot_ms", 0))
                self.sync_buffer.update_attitude(
                    roll_rad=roll_rad,
                    pitch_rad=pitch_rad,
                    yaw_rad=yaw_rad,
                    time_boot_ms=t_boot_ms,
                )
                self.last_telemetry_time = now
                notify_telemetry = True

            elif mtype == "SYS_STATUS":
                vbat = int(msg.voltage_battery)
                ibat = int(msg.current_battery)
                rem = int(msg.battery_remaining)
                self.telemetry["voltage_battery"] = round(vbat / 1000.0, 2) if vbat > 0 else 0.0
                self.telemetry["current_battery"] = round(ibat / 100.0, 2) if ibat >= 0 else 0.0
                self.telemetry["battery_remaining"] = rem if (0 <= rem <= 100) else -1
                self.last_telemetry_time = now
                notify_telemetry = True

            elif mtype == "BATTERY_STATUS":
                voltages = list(getattr(msg, "voltages", []))
                pack_v = 0.0
                if voltages and voltages[0] != 65535 and voltages[0] > 5000:
                    pack_v = round(voltages[0] / 1000.0, 2)
                else:
                    valid_cells = [v for v in voltages if 0 < v < 6000]
                    if valid_cells:
                        pack_v = round(sum(valid_cells) / 1000.0, 2)
                if pack_v > 0:
                    self.telemetry["voltage_battery"] = pack_v
                curr = int(getattr(msg, "current_battery", -1))
                if curr >= 0:
                    self.telemetry["current_battery"] = round(curr / 100.0, 2)
                consumed = int(getattr(msg, "current_consumed", -1))
                if consumed >= 0:
                    self.telemetry["battery_consumed_mah"] = consumed
                rem = int(getattr(msg, "battery_remaining", -1))
                if 0 <= rem <= 100:
                    self.telemetry["battery_remaining"] = rem
                self.last_telemetry_time = now
                notify_telemetry = True

            elif mtype == "MISSION_CURRENT":
                seq = int(msg.seq)
                self.telemetry["current_wp_seq"] = seq
                self.telemetry["current_mission_seq"] = seq
                self.last_telemetry_time = now

            elif mtype == "MISSION_ITEM_REACHED":
                seq = int(msg.seq)
                self.telemetry["last_reached_wp_seq"] = seq
                self.last_telemetry_time = now

            elif mtype == "RC_CHANNELS":
                channels = [int(getattr(msg, f"chan{i}_raw", 1500)) for i in range(1, 9)]
                self.telemetry["rc_channels"] = channels
                has_valid_pwm = (850 <= channels[0] <= 2150) and (850 <= channels[2] <= 2150)
                self.telemetry["rc_connected"] = has_valid_pwm
                self.telemetry["rc_failsafe"] = False
                rssi = int(getattr(msg, "rssi", 99 if has_valid_pwm else 0))
                self.telemetry["rc_rssi"] = rssi if rssi != 255 else (99 if has_valid_pwm else 0)
                deviated = any(abs(pwm - 1500) > 80 for pwm in channels[:4])
                was_override = self.telemetry["rc_override_active"]
                self.telemetry["rc_override_active"] = deviated
                if deviated and not was_override:
                    logger.warning("Pilot RC manual stick takeover detected!")
                    override_payload = dict(self.telemetry)

            elif mtype == "PARAM_VALUE":
                param_id = _decode_statustext(getattr(msg, "param_id", ""))
                self._parameters[param_id] = float(msg.param_value)
                ev = self._pending_params.get(param_id)
                if ev is not None:
                    ev.set()

            elif mtype == "STATUSTEXT":
                severity = int(getattr(msg, "severity", 6))
                text = _decode_statustext(getattr(msg, "text", ""))
                if text:
                    entry = {"ts": now, "severity": severity, "text": text}
                    self._statustext_deque.append(entry)
                    self.telemetry["last_statustext"] = text
                    self.telemetry["statustext_log"] = list(self._statustext_deque)[-15:]
                    self.telemetry["statustext_history"].insert(0, f"[{severity}] {text}")
                    if len(self.telemetry["statustext_history"]) > 20:
                        self.telemetry["statustext_history"] = self.telemetry["statustext_history"][:20]
                    low = text.lower()
                    if "prearm" in low or low.startswith("arm:"):
                        self.telemetry["prearm_errors"].append(text)
                        if len(self.telemetry["prearm_errors"]) > 20:
                            self.telemetry["prearm_errors"] = self.telemetry["prearm_errors"][-20:]
                    if "failsafe" in low and ("radio" in low or "rc" in low):
                        self.telemetry["rc_failsafe"] = True
                        self.telemetry["rc_connected"] = False
                        self.telemetry["rc_rssi"] = 0

        # Route protocol responses into dedicated non-blocking queues
        if mtype in (
            "MISSION_REQUEST",
            "MISSION_REQUEST_INT",
            "MISSION_ACK",
            "MISSION_COUNT",
            "MISSION_ITEM_INT",
            "MISSION_ITEM",
        ):
            self._put_queue_drop_oldest(self._mission_rx_queue, msg)

        elif mtype == "COMMAND_ACK":
            self._put_queue_drop_oldest(self._ack_rx_queue, msg)
            cmd_val = int(msg.command)
            res_val = int(msg.result)
            ack_rec = {
                "command": cmd_val,
                "result": res_val,
                "result_name": MAV_RESULT.get(res_val, f"RESULT_{res_val}"),
                "timestamp": now,
            }
            logger.info(f"Received COMMAND_ACK for cmd {cmd_val}: {ack_rec['result_name']} ({res_val})")
            with self._ack_cond:
                self._ack_mailbox[cmd_val] = ack_rec
                self._ack_cond.notify_all()

        if override_payload:
            for cb in list(self._override_callbacks):
                try:
                    cb(override_payload)
                except Exception:
                    pass

        if notify_telemetry:
            snapshot = self.get_telemetry()
            self._record_telemetry_history(snapshot)
            if self._blackbox is not None:
                try:
                    self._blackbox.log_telemetry(snapshot)
                except Exception:
                    pass
            for sub in list(self._subscribers):
                try:
                    sub(snapshot)
                except Exception:
                    pass

    @staticmethod
    def _put_queue_drop_oldest(q: queue.Queue, item: Any) -> None:
        try:
            q.put_nowait(item)
        except queue.Full:
            try:
                q.get_nowait()
            except queue.Empty:
                pass
            try:
                q.put_nowait(item)
            except queue.Full:
                pass

    @staticmethod
    def _drain_queue(q: queue.Queue) -> None:
        while True:
            try:
                q.get_nowait()
            except queue.Empty:
                break

    # -------------------------------------------------------------------------
    # Thread-Safe TX Helpers & Stream Rates
    # -------------------------------------------------------------------------

    def _send_mav(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> bool:
        master = self._master
        if master is None or self.is_simulation:
            return False
        with self._tx_lock:
            fn(*args, **kwargs)
            self.packets_sent_total += 1
            self.telemetry["packets_sent_total"] = self.packets_sent_total
        return True

    def send_packet(self, packet: bytes) -> bool:
        """Transmits raw MAVLink packet bytes under `_tx_lock` (for WS pass-through)."""
        with self._state_lock:
            self.packets_sent_total += 1
            self.telemetry["packets_sent_total"] = self.packets_sent_total
        master = self._master
        if master is not None and not self.is_simulation:
            try:
                with self._tx_lock:
                    master.write(packet)
                return True
            except Exception as e:
                logger.error(f"Error transmitting raw MAVLink frame: {e}")
                return False
        return True

    def build_mission_clear_all_packet(self, mission_type: int = 0) -> bytes:
        """Encodes MAVLink v2 MISSION_CLEAR_ALL packet using official pymavlink."""
        msg = self._offline_mav.mission_clear_all_encode(
            self.target_system, self.target_component, int(mission_type)
        )
        return bytes(msg.pack(self._offline_mav))

    def send_heartbeat(self) -> None:
        master = self._master
        if master is None or self.is_simulation:
            return
        try:
            self._send_mav(
                master.mav.heartbeat_send,
                mavutil.mavlink.MAV_TYPE_GCS,
                mavutil.mavlink.MAV_AUTOPILOT_INVALID,
                0,
                0,
                mavutil.mavlink.MAV_STATE_ACTIVE,
            )
        except Exception:
            pass

    def _request_telemetry_streams(self) -> None:
        """Requests telemetry streams via MAV_CMD_SET_MESSAGE_INTERVAL + legacy fallback."""
        master = self._master
        if master is None or self.is_simulation:
            return
        intervals_hz = [
            (33, 10),  # GLOBAL_POSITION_INT
            (30, 5),   # ATTITUDE
            (74, 5),   # VFR_HUD
            (24, 2),   # GPS_RAW_INT
            (1, 2),    # SYS_STATUS
        ]
        for msg_id, hz in intervals_hz:
            interval_us = float(int(1_000_000 / hz))
            try:
                self._send_mav(
                    master.mav.command_long_send,
                    self.target_system,
                    self.target_component,
                    MAV_CMD_SET_MESSAGE_INTERVAL,
                    0,
                    float(msg_id),
                    interval_us,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                )
            except Exception:
                pass

        for stream_id, rate in ((1, 2), (2, 2), (3, 2), (6, 10), (10, 5), (11, 5)):
            try:
                self._send_mav(
                    master.mav.request_data_stream_send,
                    self.target_system,
                    self.target_component,
                    stream_id,
                    rate,
                    1,
                )
            except Exception:
                pass

    def request_all_data_streams(self, rate_hz: int = 5) -> None:
        """Public alias to request telemetry stream rates."""
        self._request_telemetry_streams()

    # -------------------------------------------------------------------------
    # Synchronous Command & ACK Helper
    # -------------------------------------------------------------------------

    def execute_command_and_wait_ack(
        self,
        command: int,
        p1: float = 0.0,
        p2: float = 0.0,
        p3: float = 0.0,
        p4: float = 0.0,
        p5: float = 0.0,
        p6: float = 0.0,
        p7: float = 0.0,
        timeout_s: float = 2.5,
        abort_event: Optional[threading.Event] = None,
    ) -> Tuple[bool, str, int]:
        """Transmits MAVLink COMMAND_LONG under `_tx_lock` and awaits matching COMMAND_ACK."""
        if self.is_simulation or self._master is None:
            return True, "MAV_RESULT_ACCEPTED", 0

        cmd_int = int(command)
        send_ts = time.time()
        with self._ack_cond:
            prev = self._ack_mailbox.get(cmd_int)
            prev_ts = prev["timestamp"] if prev else 0.0

        master = self._master
        try:
            self._send_mav(
                master.mav.command_long_send,
                self.target_system,
                self.target_component,
                cmd_int,
                0,
                float(p1),
                float(p2),
                float(p3),
                float(p4),
                float(p5),
                float(p6),
                float(p7),
            )
        except Exception as exc:
            logger.error(f"Failed sending COMMAND_LONG {cmd_int}: {exc}")
            return False, f"TX_ERROR: {exc}", -1

        deadline = send_ts + float(timeout_s)
        with self._ack_cond:
            while True:
                if abort_event is not None and abort_event.is_set():
                    return False, "ABORTED", -1
                rec = self._ack_mailbox.get(cmd_int)
                if rec is not None and rec["timestamp"] > prev_ts and rec["timestamp"] >= send_ts - 0.001:
                    code = int(rec["result"])
                    return (code == 0), rec["result_name"], code
                remaining = deadline - time.time()
                if remaining <= 0:
                    return False, "COMMAND_TIMEOUT", -1
                self._ack_cond.wait(timeout=min(0.1, remaining))

    def set_parameter(
        self, param_id: str, value: float, param_type: int = 9, timeout_s: float = 3.0
    ) -> Tuple[bool, str, float]:
        param_id_clean = param_id.strip()
        if self.is_simulation or self._master is None:
            with self._state_lock:
                self._parameters[param_id_clean] = float(value)
            return True, "PARAM_ACCEPTED_SIMULATION", float(value)

        param_event = threading.Event()
        with self._state_lock:
            self._pending_params[param_id_clean] = param_event

        master = self._master
        param_bytes = param_id_clean.encode("ascii")[:16].ljust(16, b"\x00")
        self._send_mav(
            master.mav.param_set_send,
            self.target_system,
            self.target_component,
            param_bytes,
            float(value),
            int(param_type),
        )

        got_value = param_event.wait(timeout=timeout_s)
        with self._state_lock:
            self._pending_params.pop(param_id_clean, None)
            confirmed_val = self._parameters.get(param_id_clean, float(value))
        if not got_value:
            return False, "PARAM_SET_TIMEOUT", float(value)
        return True, "PARAM_ACCEPTED", confirmed_val

    def get_parameter(self, param_id: str) -> Optional[float]:
        with self._state_lock:
            return self._parameters.get(param_id.strip())

    # -------------------------------------------------------------------------
    # Mission Table Normalization, Upload & Mandatory EEPROM Read-Back
    # -------------------------------------------------------------------------

    def _normalize_arducopter_items(
        self, mission_payload: Dict[str, Any], wrap_missing: bool = True
    ) -> Dict[str, Any]:
        """
        Builds exact integer-encoded ArduCopter MAVLink v2 mission list from either:
        - Step 1 pre-normalized `items` / `waypoints` payloads
        - High-level shape payloads (`circle` -> MAV_CMD_NAV_LOITER_TURNS 18, `rectangle`/`waypoints` -> cmd 16)
        """
        payload = mission_payload if isinstance(mission_payload, dict) else {"items": mission_payload}
        telem = self.get_telemetry()
        live_gps_ok = (
            abs(float(telem.get("lat", 0.0))) > 0.001
            and abs(float(telem.get("lon", 0.0))) > 0.001
            and int(telem.get("gps_fix_type", 0)) >= 3
        )
        live_lat = float(telem.get("lat", 0.0)) if live_gps_ok else 0.0
        live_lon = float(telem.get("lon", 0.0)) if live_gps_ok else 0.0

        raw_items = payload.get("items")
        if not isinstance(raw_items, list):
            raw_items = payload.get("waypoints")

        norm_items: List[Dict[str, Any]] = []
        mission_type = str(payload.get("mission_type") or payload.get("type") or "").strip().lower()
        first_wp_seq = int(payload.get("first_wp_seq", 2) or 2)
        takeoff_alt = float(payload.get("takeoff_alt", payload.get("altitude_m", 10.0)) or 10.0)

        def _fallback_coord() -> Tuple[float, float]:
            if live_gps_ok:
                return live_lat, live_lon
            center = payload.get("center") or {}
            c_lat = float(center.get("lat", 0.0) or 0.0)
            c_lon = float(center.get("lon", 0.0) or 0.0)
            if abs(c_lat) > 0.001 and abs(c_lon) > 0.001:
                return c_lat, c_lon
            for src_key in ("items", "waypoints", "points"):
                seq_list = payload.get(src_key)
                if isinstance(seq_list, list):
                    for wp in seq_list:
                        if isinstance(wp, dict):
                            wlat = float(wp.get("lat", 0.0) or 0.0)
                            wlon = float(wp.get("lon", wp.get("lng", 0.0)) or 0.0)
                            if abs(wlat) > 0.001 and abs(wlon) > 0.001:
                                return wlat, wlon
            return float(telem.get("home_lat", 13.0827)), float(telem.get("home_lon", 80.2707))

        home_lat, home_lon = _fallback_coord()

        if mission_type == "circle" and not isinstance(raw_items, list):
            center = payload.get("center") or {}
            c_lat = float(center.get("lat", payload.get("lat", 0.0)))
            c_lon = float(center.get("lon", payload.get("lon", 0.0)))
            if abs(c_lat) < 0.001 or abs(c_lon) < 0.001:
                raise ValueError("Invalid circle center coordinates.")
            radius_m = float(payload.get("radius_m", payload.get("radius", 10.0)))
            if radius_m <= 0.0:
                raise ValueError("Circle radius_m must be positive.")
            laps = max(1, int(payload.get("laps", 1) or 1))
            alt_m = float(payload.get("altitude_m", payload.get("altitude", takeoff_alt)))
            takeoff_alt = alt_m
            direction = str(payload.get("direction", "CW")).upper()
            signed_radius = -abs(radius_m) if direction == "CCW" else abs(radius_m)

            norm_items = [
                self._encode_item(0, 16, 0, 1, 1, 0.0, 0.0, 0.0, 0.0, home_lat, home_lon, 0.0),
                self._encode_item(1, 22, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, home_lat, home_lon, alt_m),
                self._encode_item(
                    2,
                    18,
                    6,
                    0,
                    1,
                    float(laps),
                    0.0,
                    float(signed_radius),
                    1.0,
                    c_lat,
                    c_lon,
                    alt_m,
                ),
                self._encode_item(3, 20, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
            ]
            first_wp_seq = 2

        elif isinstance(raw_items, list) and raw_items:
            first_cmd = int(raw_items[0].get("command", 16) or 16)
            first_act = str(raw_items[0].get("action", "")).upper()
            try:
                first_alt = float(raw_items[0].get("alt", -1.0))
            except (TypeError, ValueError):
                first_alt = -1.0

            has_explicit_table = (
                len(raw_items) >= 3
                and (first_act == "HOME" or raw_items[0].get("seq") == 0 or abs(first_alt) < 1e-6)
                and int(raw_items[1].get("command", 0) or 0) == 22
            )

            if has_explicit_table or not wrap_missing:
                for idx, it in enumerate(raw_items):
                    cmd = int(it.get("command", 16) or 16)
                    raw_frame = it.get("frame")
                    if idx == 0 and has_explicit_table:
                        frame = 0
                        wlat = float(it.get("lat", 0.0) or 0.0)
                        wlon = float(it.get("lon", it.get("lng", 0.0)) or 0.0)
                        if abs(wlat) < 0.001 and abs(wlon) < 0.001:
                            wlat, wlon = home_lat, home_lon
                        walt = 0.0
                    else:
                        if raw_frame is None or int(raw_frame) == 3:
                            frame = 6
                        else:
                            frame = int(raw_frame)
                        wlat = float(it.get("lat", 0.0) or 0.0)
                        wlon = float(it.get("lon", it.get("lng", 0.0)) or 0.0)
                        walt = 0.0 if cmd in (20, 21) else float(it.get("alt", it.get("altitude_m", takeoff_alt)))
                    if cmd == 22:
                        takeoff_alt = walt
                    norm_items.append(
                        self._encode_item(
                            seq=idx,
                            command=cmd,
                            frame=frame,
                            current=1 if idx == 0 else 0,
                            autocontinue=int(it.get("autocontinue", 1)),
                            param1=float(it.get("param1", 0.0) or 0.0),
                            param2=float(it.get("param2", 0.0 if idx == 0 or cmd in (20, 21, 22) else 1.5) or 0.0),
                            param3=float(it.get("param3", 0.0) or 0.0),
                            param4=float(it.get("param4", 0.0) or 0.0),
                            lat=wlat,
                            lon=wlon,
                            alt=walt,
                        )
                    )
                first_wp_seq = int(payload.get("first_wp_seq", 2) or 2)
            else:
                # Plain nav waypoint / rectangle points list -> wrap deterministically
                pts = raw_items
                first_alt_nav = float(pts[0].get("alt", pts[0].get("altitude_m", takeoff_alt)))
                takeoff_alt = float(payload.get("takeoff_alt", payload.get("altitude_m", first_alt_nav)))
                norm_items.append(self._encode_item(0, 16, 0, 1, 1, 0.0, 0.0, 0.0, 0.0, home_lat, home_lon, 0.0))
                norm_items.append(self._encode_item(1, 22, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, home_lat, home_lon, takeoff_alt))
                seq = 2
                has_terminal = False
                for pt in pts:
                    cmd = int(pt.get("command", 16) or 16)
                    if cmd in (20, 21):
                        has_terminal = True
                        norm_items.append(self._encode_item(seq, cmd, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
                        seq += 1
                        continue
                    wlat = float(pt.get("lat", 0.0))
                    wlon = float(pt.get("lon", pt.get("lng", 0.0)))
                    walt = float(pt.get("alt", pt.get("altitude_m", takeoff_alt)))
                    norm_items.append(
                        self._encode_item(
                            seq,
                            cmd if cmd in (16, 18, 82) else 16,
                            6,
                            0,
                            1,
                            float(pt.get("param1", 0.0) or 0.0),
                            float(pt.get("param2", 1.5) or 1.5),
                            float(pt.get("param3", 0.0) or 0.0),
                            float(pt.get("param4", 0.0) or 0.0),
                            wlat,
                            wlon,
                            walt,
                        )
                    )
                    seq += 1
                if not has_terminal:
                    end_cmd = 21 if str(payload.get("end_action", "RTL")).upper() == "LAND" else 20
                    norm_items.append(self._encode_item(seq, end_cmd, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
                first_wp_seq = 2
        elif isinstance(payload.get("points"), list) and payload["points"]:
            pts = payload["points"]
            takeoff_alt = float(payload.get("altitude_m", takeoff_alt))
            norm_items.append(self._encode_item(0, 16, 0, 1, 1, 0.0, 0.0, 0.0, 0.0, home_lat, home_lon, 0.0))
            norm_items.append(self._encode_item(1, 22, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, home_lat, home_lon, takeoff_alt))
            for idx, pt in enumerate(pts):
                wlat = float(pt.get("lat", 0.0))
                wlon = float(pt.get("lon", pt.get("lng", 0.0)))
                walt = float(pt.get("alt", pt.get("altitude_m", takeoff_alt)))
                norm_items.append(
                    self._encode_item(2 + idx, 16, 6, 0, 1, 0.0, 1.5, 0.0, 0.0, wlat, wlon, walt)
                )
            end_cmd = 21 if str(payload.get("end_action", "RTL")).upper() == "LAND" else 20
            norm_items.append(
                self._encode_item(2 + len(pts), end_cmd, 6, 0, 1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
            )
            first_wp_seq = 2
        else:
            raise ValueError("Empty or invalid mission payload.")

        return {
            "upload_id": payload.get("upload_id") or f"UPL_{int(time.time() * 1000)}",
            "items": norm_items,
            "takeoff_alt": float(takeoff_alt),
            "first_wp_seq": int(first_wp_seq),
        }

    @staticmethod
    def _encode_item(
        seq: int,
        command: int,
        frame: int,
        current: int,
        autocontinue: int,
        param1: float,
        param2: float,
        param3: float,
        param4: float,
        lat: float,
        lon: float,
        alt: float,
    ) -> Dict[str, Any]:
        return {
            "seq": int(seq),
            "command": int(command),
            "frame": int(frame),
            "current": int(current),
            "autocontinue": int(autocontinue),
            "param1": float(param1),
            "param2": float(param2),
            "param3": float(param3),
            "param4": float(param4),
            "x": int(round(float(lat) * 1e7)),
            "y": int(round(float(lon) * 1e7)),
            "z": float(alt),
            "lat": float(lat),
            "lon": float(lon),
            "alt": float(alt),
        }

    def upload_mission_verified(
        self,
        mission_payload: Dict[str, Any],
        progress_cb: Optional[Callable[[str, int, Optional[str]], None]] = None,
        wrap_missing: bool = True,
    ) -> Dict[str, Any]:
        """
        Normalizes waypoints/shapes, executes dual Int/Legacy MAVLink upload handshake,
        and performs mandatory EEPROM read-back verification (`MISSION_REQUEST_LIST` +
        `MISSION_REQUEST_INT` spot verification).
        """
        try:
            normalized = self._normalize_arducopter_items(mission_payload, wrap_missing=wrap_missing)
        except Exception as exc:
            err_msg = str(exc)
            if progress_cb:
                progress_cb("FAILED", 0, err_msg)
            return {
                "ok": False,
                "status": "FAILED",
                "verified_count": 0,
                "expected_count": 0,
                "error_message": err_msg,
            }

        items = normalized["items"]
        expected_count = len(items)
        upload_id = normalized["upload_id"]
        takeoff_alt = normalized["takeoff_alt"]
        first_wp_seq = normalized["first_wp_seq"]

        def _notify(status: str, count: int, err: Optional[str]) -> None:
            if progress_cb:
                try:
                    progress_cb(status, count, err)
                except Exception:
                    pass

        with self._state_lock:
            self._uploaded_waypoints = list(items)
            self.telemetry["mission_items_count"] = expected_count
            self.telemetry["current_mission_seq"] = 0
            self.telemetry["current_wp_seq"] = 0

        if self.is_simulation or self._master is None:
            _notify("UPLOADING", 0, None)
            with self._state_lock:
                self.active_mission = {
                    "upload_id": upload_id,
                    "verified_count": expected_count,
                    "expected_count": expected_count,
                    "takeoff_alt": takeoff_alt,
                    "first_wp_seq": first_wp_seq,
                    "verified_at": time.time(),
                }
                self.telemetry["active_upload_id"] = upload_id
            logger.info(f"[SIMULATION] Uploaded and verified {expected_count} mission items.")
            _notify("VERIFIED", expected_count, None)
            return {
                "ok": True,
                "status": "VERIFIED",
                "verified_count": expected_count,
                "expected_count": expected_count,
                "error_message": None,
            }

        with self._mission_op_lock:
            master = self._master
            if master is None:
                err = "MAVLink transport closed before upload."
                _notify("FAILED", 0, err)
                return {
                    "ok": False,
                    "status": "FAILED",
                    "verified_count": 0,
                    "expected_count": expected_count,
                    "error_message": err,
                }

            self._drain_queue(self._mission_rx_queue)
            _notify("UPLOADING", 0, None)

            # 1. Clear existing EEPROM (up to 3 attempts, 3.0s wait each)
            clear_acked = False
            for _attempt in range(3):
                self._drain_queue(self._mission_rx_queue)
                self._send_mav(
                    master.mav.mission_clear_all_send,
                    self.target_system,
                    self.target_component,
                    0,
                )
                ack = self._wait_mission_msg(("MISSION_ACK",), timeout_s=3.0)
                if ack is not None:
                    ack_type = int(ack.type)
                    if ack_type != 0:
                        err = f"Mission clear rejected: {MAV_MISSION_RESULT.get(ack_type, f'ERROR_{ack_type}')}"
                        _notify("FAILED", 0, err)
                        return {
                            "ok": False,
                            "status": "FAILED",
                            "verified_count": 0,
                            "expected_count": expected_count,
                            "error_message": err,
                        }
                    clear_acked = True
                    break
            if not clear_acked:
                err = "Pixhawk did not ACK MISSION_CLEAR_ALL after 3 attempts."
                _notify("FAILED", 0, err)
                return {
                    "ok": False,
                    "status": "FAILED",
                    "verified_count": 0,
                    "expected_count": expected_count,
                    "error_message": err,
                }

            # 2. Initiate transfer & serve MISSION_REQUEST_INT / MISSION_REQUEST
            self._drain_queue(self._mission_rx_queue)
            self._send_mav(
                master.mav.mission_count_send,
                self.target_system,
                self.target_component,
                expected_count,
                0,
            )

            upload_start = time.time()
            total_budget_s = 30.0
            received_first_req = False
            count_attempts = 1
            ack_ok = False
            fail_reason: Optional[str] = None

            while time.time() - upload_start < total_budget_s:
                remaining = max(0.1, min(3.0, total_budget_s - (time.time() - upload_start)))
                try:
                    msg = self._mission_rx_queue.get(timeout=remaining)
                except queue.Empty:
                    if not received_first_req and count_attempts < 3:
                        count_attempts += 1
                        self._send_mav(
                            master.mav.mission_count_send,
                            self.target_system,
                            self.target_component,
                            expected_count,
                            0,
                        )
                        continue
                    fail_reason = "Mission upload handshake timed out awaiting Pixhawk item request/ACK."
                    break

                mtype = msg.get_type()
                if mtype in ("MISSION_REQUEST_INT", "MISSION_REQUEST"):
                    received_first_req = True
                    req_seq = int(msg.seq)
                    if req_seq < 0 or req_seq >= expected_count:
                        fail_reason = f"Pixhawk requested out-of-range seq {req_seq} (count={expected_count})."
                        break
                    it = items[req_seq]
                    self._send_mav(
                        master.mav.mission_item_int_send,
                        self.target_system,
                        self.target_component,
                        it["seq"],
                        it["frame"],
                        it["command"],
                        it["current"],
                        it["autocontinue"],
                        it["param1"],
                        it["param2"],
                        it["param3"],
                        it["param4"],
                        it["x"],
                        it["y"],
                        it["z"],
                        0,
                    )
                elif mtype == "MISSION_ACK":
                    ack_type = int(msg.type)
                    if ack_type == 0:
                        ack_ok = True
                    else:
                        fail_reason = f"Pixhawk rejected mission upload: {MAV_MISSION_RESULT.get(ack_type, f'ERROR_{ack_type}')}"
                    break

            if not ack_ok:
                err = fail_reason or "Mission upload failed without MAV_MISSION_ACCEPTED."
                _notify("FAILED", 0, err)
                return {
                    "ok": False,
                    "status": "FAILED",
                    "verified_count": 0,
                    "expected_count": expected_count,
                    "error_message": err,
                }

            # 3. Mandatory EEPROM Read-Back Verification
            verified_count = self._readback_mission_count()
            if verified_count is None:
                err = "EEPROM read-back timeout: Pixhawk did not reply to MISSION_REQUEST_LIST."
                _notify("FAILED", 0, err)
                return {
                    "ok": False,
                    "status": "FAILED",
                    "verified_count": 0,
                    "expected_count": expected_count,
                    "error_message": err,
                }

            if verified_count != expected_count or verified_count < 3:
                err = f"EEPROM read-back mismatch: expected {expected_count}, Pixhawk stored {verified_count}"
                _notify("FAILED", verified_count, err)
                return {
                    "ok": False,
                    "status": "FAILED",
                    "verified_count": verified_count,
                    "expected_count": expected_count,
                    "error_message": err,
                }

            # Spot-check Seq 1 (Takeoff) and first_wp_seq (first shape waypoint)
            check_seqs = [1]
            if 0 <= first_wp_seq < expected_count and first_wp_seq not in check_seqs:
                check_seqs.append(first_wp_seq)

            for seq_idx in check_seqs:
                read_item = self._readback_mission_item(seq_idx)
                if read_item is None:
                    err = f"EEPROM read-back item seq {seq_idx} timed out."
                    _notify("FAILED", 0, err)
                    return {
                        "ok": False,
                        "status": "FAILED",
                        "verified_count": 0,
                        "expected_count": expected_count,
                        "error_message": err,
                    }
                expected_cmd = items[seq_idx]["command"]
                actual_cmd = int(read_item.command)
                if actual_cmd != expected_cmd:
                    err = (
                        f"EEPROM read-back command mismatch at seq {seq_idx}: "
                        f"expected cmd {expected_cmd}, stored {actual_cmd}"
                    )
                    _notify("FAILED", 0, err)
                    return {
                        "ok": False,
                        "status": "FAILED",
                        "verified_count": 0,
                        "expected_count": expected_count,
                        "error_message": err,
                    }
                if seq_idx == first_wp_seq and expected_cmd not in (20, 21):
                    rx_x = abs(float(read_item.x))
                    rx_y = abs(float(read_item.y))
                    if rx_x < 1e-3 and rx_y < 1e-3:
                        err = f"EEPROM read-back coordinates at seq {seq_idx} are zero!"
                        _notify("FAILED", 0, err)
                        return {
                            "ok": False,
                            "status": "FAILED",
                            "verified_count": 0,
                            "expected_count": expected_count,
                            "error_message": err,
                        }

            # Close read-back transaction cleanly
            self._send_mav(
                master.mav.mission_ack_send,
                self.target_system,
                self.target_component,
                0,
                0,
            )

            with self._state_lock:
                self.active_mission = {
                    "upload_id": upload_id,
                    "verified_count": verified_count,
                    "expected_count": expected_count,
                    "takeoff_alt": takeoff_alt,
                    "first_wp_seq": first_wp_seq,
                    "verified_at": time.time(),
                }
                self.telemetry["active_upload_id"] = upload_id
                self.telemetry["mission_items_count"] = verified_count

            logger.info(
                f"[EEPROM VERIFIED] {verified_count}/{expected_count} mission items confirmed in Pixhawk."
            )
            _notify("VERIFIED", verified_count, None)
            return {
                "ok": True,
                "status": "VERIFIED",
                "verified_count": verified_count,
                "expected_count": expected_count,
                "error_message": None,
            }

    def _wait_mission_msg(self, valid_types: Tuple[str, ...], timeout_s: float = 3.0) -> Optional[Any]:
        deadline = time.time() + float(timeout_s)
        while True:
            rem = deadline - time.time()
            if rem <= 0:
                return None
            try:
                msg = self._mission_rx_queue.get(timeout=rem)
            except queue.Empty:
                return None
            if msg.get_type() in valid_types:
                return msg

    def _readback_mission_count(self) -> Optional[int]:
        master = self._master
        if master is None:
            return None
        for _ in range(3):
            self._drain_queue(self._mission_rx_queue)
            self._send_mav(
                master.mav.mission_request_list_send,
                self.target_system,
                self.target_component,
                0,
            )
            cnt_msg = self._wait_mission_msg(("MISSION_COUNT",), timeout_s=3.0)
            if cnt_msg is not None:
                return int(cnt_msg.count)
        return None

    def _readback_mission_item(self, seq: int) -> Optional[Any]:
        master = self._master
        if master is None:
            return None
        for _ in range(3):
            self._drain_queue(self._mission_rx_queue)
            self._send_mav(
                master.mav.mission_request_int_send,
                self.target_system,
                self.target_component,
                int(seq),
                0,
            )
            deadline = time.time() + 3.0
            while True:
                msg = self._wait_mission_msg(("MISSION_ITEM_INT", "MISSION_ITEM"), timeout_s=max(0.05, deadline - time.time()))
                if msg is None:
                    break
                if int(msg.seq) == int(seq):
                    return msg
        return None

    def upload_mission(
        self, waypoints: List[Dict[str, Any]], timeout_s: float = 10.0
    ) -> Tuple[bool, str, int]:
        """Backward-compatible tuple interface around `upload_mission_verified`."""
        if not waypoints:
            return False, "EMPTY_WAYPOINTS", -1
        res = self.upload_mission_verified(
            {"items": waypoints},
            wrap_missing=False,
        )
        if res.get("ok"):
            return True, "MAV_MISSION_ACCEPTED", 0
        return False, res.get("error_message") or "UPLOAD_FAILED", -1

    def get_uploaded_waypoints(self) -> List[Dict[str, Any]]:
        with self._state_lock:
            return list(self._uploaded_waypoints)

    # -------------------------------------------------------------------------
    # Local Onboard Atomic Flight Executor
    # -------------------------------------------------------------------------

    def _collect_statustext_since(self, since_ts: float) -> List[str]:
        with self._state_lock:
            return [entry["text"] for entry in self._statustext_deque if entry["ts"] >= since_ts]

    def execute_verified_mission(
        self,
        cmd_payload: Dict[str, Any],
        abort_event: Optional[threading.Event] = None,
    ) -> Dict[str, Any]:
        """
        Executes full verified flight sequence locally over UART without 4G delays:
          GUIDED -> ARM (no force) -> TAKEOFF -> 10 Hz climb monitor ->
          MISSION_SET_CURRENT(first_wp_seq) -> AUTO
        Aborts cleanly on `abort_event`, pilot RC/mode takeover, prearm denial, or disarm.
        """
        abort_ev = abort_event or threading.Event()
        payload = cmd_payload or {}
        upload_id = payload.get("upload_id")
        first_wp_seq = int(payload.get("first_wp_seq", 2) or 2)
        takeoff_alt = float(
            payload.get("takeoff_alt")
            or (self.active_mission or {}).get("takeoff_alt")
            or 10.0
        )

        if self.is_simulation or self._master is None:
            if abort_ev.is_set():
                return {"ok": False, "error_message": "Aborted by safety command"}
            if not self.set_mode("GUIDED"):
                return {"ok": False, "error_message": "Failed to engage GUIDED"}
            if not self.arm(force=False):
                return {"ok": False, "error_message": "Arming rejected in simulation"}
            with self._state_lock:
                self.telemetry["relative_alt"] = takeoff_alt
                self.telemetry["altitude_m"] = takeoff_alt
                self.telemetry["is_in_air"] = True
                self.telemetry["is_landed"] = False
                self.telemetry["current_wp_seq"] = first_wp_seq
                self.telemetry["current_mission_seq"] = first_wp_seq
            self.set_mode("AUTO")
            return {
                "ok": True,
                "result": {
                    "mode": "AUTO",
                    "active_wp_seq": first_wp_seq,
                    "takeoff_alt_reached": round(takeoff_alt, 2),
                    "upload_id": upload_id,
                },
            }

        master = self._master

        # 1. Pre-flight Safety Checks
        if abort_ev.is_set():
            return {"ok": False, "error_message": "Aborted by safety command"}

        now = time.time()
        hb_age = now - self.last_heartbeat_time if self.last_heartbeat_time > 0 else 999.0
        if hb_age > 3.0:
            return {"ok": False, "error_message": f"Pixhawk HEARTBEAT stale ({hb_age:.1f}s > 3.0s)."}

        if self.active_mission is None or (upload_id and self.active_mission.get("upload_id") != upload_id):
            with self._mission_op_lock:
                rb_count = self._readback_mission_count()
            if rb_count is None or rb_count < 3:
                return {
                    "ok": False,
                    "error_message": f"Verified EEPROM mission missing on Pixhawk (count={rb_count}).",
                }
            if upload_id and self.active_mission and self.active_mission.get("upload_id") != upload_id:
                logger.info(
                    f"Using EEPROM read-back mission ({rb_count} items) for upload_id={upload_id}."
                )

        t_snap = self.get_telemetry()
        fix_type = int(t_snap.get("gps_fix_type", t_snap.get("fix_type", 0)))
        sats = int(t_snap.get("satellites", t_snap.get("satellites_visible", 0)))
        min_sats = int(os.getenv("SKYCON_MIN_SATS", "10"))
        if fix_type < 3 or sats < min_sats:
            return {
                "ok": False,
                "error_message": (
                    f"GPS pre-flight check failed: fix_type={fix_type}, "
                    f"satellites={sats} (required fix>=3, sats>={min_sats})."
                ),
            }

        arm_start_ts = time.time()

        # 2. Switch to GUIDED
        mode_res = self.set_mode_verified("GUIDED", timeout_s=4.0, abort_event=abort_ev)
        if abort_ev.is_set():
            return {"ok": False, "error_message": "Aborted by safety command"}
        if not mode_res.get("confirmed"):
            return {"ok": False, "error_message": mode_res.get("message", "Failed to engage GUIDED mode.")}

        # 3. Arm Motors (NO force-arm — param2=0.0)
        arm_cmd_ts = time.time()
        arm_ok, arm_ack_name, _ = self.execute_command_and_wait_ack(
            command=400, p1=1.0, p2=0.0, timeout_s=2.5, abort_event=abort_ev
        )
        if abort_ev.is_set():
            return {"ok": False, "error_message": "Aborted by safety command"}

        armed_confirmed = False
        if arm_ok:
            arm_deadline = time.time() + 5.0
            while time.time() < arm_deadline:
                if abort_ev.is_set():
                    return {"ok": False, "error_message": "Aborted by safety command"}
                if self.get_telemetry().get("armed"):
                    armed_confirmed = True
                    break
                time.sleep(0.1)

        if not armed_confirmed:
            # Allow brief window for trailing STATUSTEXT prearm error frame to arrive
            wait_st_until = time.time() + 0.35
            while time.time() < wait_st_until:
                if self._collect_statustext_since(arm_cmd_ts):
                    break
                time.sleep(0.05)
            msgs = self._collect_statustext_since(arm_cmd_ts) or self._collect_statustext_since(arm_start_ts)
            if msgs:
                reason = "; ".join(msgs)
            elif not arm_ok:
                reason = arm_ack_name
            else:
                reason = "Timed out awaiting armed HEARTBEAT"
            return {"ok": False, "error_message": f"Arming rejected: {reason}"}

        # 4. Command Takeoff (MAV_CMD_NAV_TAKEOFF cmd 22)
        tk_start_ts = time.time()
        tk_ok, tk_ack_name, _ = self.execute_command_and_wait_ack(
            command=22, p7=float(takeoff_alt), timeout_s=3.0, abort_event=abort_ev
        )
        if abort_ev.is_set():
            return {"ok": False, "error_message": "Aborted by safety command"}
        if not tk_ok:
            if not self.get_telemetry().get("is_in_air"):
                self.execute_command_and_wait_ack(command=400, p1=0.0, p2=0.0, timeout_s=1.5)
            msgs = self._collect_statustext_since(tk_start_ts)
            reason = "; ".join(msgs) if msgs else tk_ack_name
            return {"ok": False, "error_message": f"Takeoff rejected: {reason}"}

        # 5. Monitor Climb Locally at 10 Hz (up to 35.0s)
        climb_deadline = time.time() + 35.0
        level_since: Optional[float] = None
        reached_alt = 0.0
        climb_ok = False

        while time.time() < climb_deadline:
            if abort_ev.is_set():
                return {"ok": False, "error_message": "Aborted by safety command"}

            cur = self.get_telemetry()
            cur_mode = cur.get("flight_mode", "UNKNOWN")
            if cur_mode != "GUIDED":
                return {
                    "ok": False,
                    "error_message": f"Aborted: pilot/external mode change to {cur_mode}",
                }
            if not cur.get("armed"):
                return {
                    "ok": False,
                    "error_message": "Aborted: vehicle disarmed mid-climb",
                }

            reached_alt = float(cur.get("relative_alt", 0.0))
            vz = float(cur.get("vz", 0.0))

            if reached_alt >= max(takeoff_alt * 0.85, takeoff_alt - 1.0):
                climb_ok = True
                break

            if reached_alt >= takeoff_alt * 0.70 and abs(vz) < 0.25:
                if level_since is None:
                    level_since = time.time()
                elif time.time() - level_since >= 1.5:
                    climb_ok = True
                    break
            else:
                level_since = None

            time.sleep(0.1)

        if not climb_ok:
            return {
                "ok": False,
                "error_message": f"Climb timeout at {reached_alt:.2f}m (target {takeoff_alt:.2f}m).",
            }

        # 6. Point Mission Sequencer to First Shape Waypoint (`first_wp_seq`)
        wp_set_confirmed = False
        for _attempt in range(3):
            if abort_ev.is_set():
                return {"ok": False, "error_message": "Aborted by safety command"}
            if self.get_telemetry().get("flight_mode") != "GUIDED":
                cur_m = self.get_telemetry().get("flight_mode")
                return {"ok": False, "error_message": f"Aborted: pilot/external mode change to {cur_m}"}

            self._send_mav(
                master.mav.mission_set_current_send,
                self.target_system,
                self.target_component,
                int(first_wp_seq),
            )
            wp_deadline = time.time() + 3.0
            while time.time() < wp_deadline:
                if abort_ev.is_set():
                    return {"ok": False, "error_message": "Aborted by safety command"}
                if self.get_telemetry().get("flight_mode") != "GUIDED":
                    cur_m = self.get_telemetry().get("flight_mode")
                    return {"ok": False, "error_message": f"Aborted: pilot/external mode change to {cur_m}"}
                if int(self.get_telemetry().get("current_wp_seq", -1)) == int(first_wp_seq):
                    wp_set_confirmed = True
                    break
                time.sleep(0.1)
            if wp_set_confirmed:
                break

        if not wp_set_confirmed:
            return {
                "ok": False,
                "error_message": f"Failed to set active waypoint to seq {first_wp_seq}.",
            }

        # 7. Final RC/Safety guard, then engage AUTO mode (custom_mode = 3)
        if abort_ev.is_set():
            return {"ok": False, "error_message": "Aborted by safety command"}
        if self.get_telemetry().get("flight_mode") != "GUIDED":
            cur_m = self.get_telemetry().get("flight_mode")
            return {"ok": False, "error_message": f"Aborted: pilot/external mode change to {cur_m}"}

        auto_res = self.set_mode_verified("AUTO", timeout_s=4.0, abort_event=abort_ev)
        if not auto_res.get("confirmed"):
            return {
                "ok": False,
                "error_message": auto_res.get("message", "Failed to engage AUTO mode."),
            }

        final_alt = float(self.get_telemetry().get("relative_alt", reached_alt))
        return {
            "ok": True,
            "result": {
                "mode": "AUTO",
                "active_wp_seq": first_wp_seq,
                "takeoff_alt_reached": round(final_alt, 2),
                "upload_id": upload_id,
            },
        }

    # -------------------------------------------------------------------------
    # Verified Flight Commands & Safety Primitives
    # -------------------------------------------------------------------------

    def set_current_mission_item(self, seq: int) -> bool:
        """Sets active waypoint index on autopilot."""
        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["current_mission_seq"] = seq
                self.telemetry["current_wp_seq"] = seq
            return True
        master = self._master
        ok = self._send_mav(
            master.mav.mission_set_current_send,
            self.target_system,
            self.target_component,
            int(seq),
        )
        if ok:
            with self._state_lock:
                self.telemetry["current_mission_seq"] = seq
                self.telemetry["current_wp_seq"] = seq
        return ok

    def set_mode(self, mode_name: str) -> bool:
        res = self.set_mode_verified(mode_name)
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def set_mode_verified(
        self,
        mode_name: str,
        timeout_s: float = 4.0,
        timeout: Optional[float] = None,
        abort_event: Optional[threading.Event] = None,
    ) -> Dict[str, Any]:
        eff_timeout = float(timeout if timeout is not None else timeout_s)
        target_mode = str(mode_name).upper().strip()
        mode_num = MODE_NAME_TO_INT.get(target_mode)
        if mode_num is None:
            return {
                "ok": False,
                "status": CommandStatus.COMMAND_REJECTED.value,
                "message": f"Flight mode '{mode_name}' is not recognized in ArduCopter standard mappings.",
                "confirmed": False,
            }

        logger.info(f"Commanding flight mode transition to {target_mode} ({mode_num})")

        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["flight_mode"] = target_mode
                self.telemetry["mode"] = target_mode
                self.telemetry["custom_mode"] = mode_num
            return {
                "ok": True,
                "status": CommandStatus.STATE_CONFIRMED.value,
                "flight_mode": target_mode,
                "mode": target_mode,
                "custom_mode": mode_num,
                "confirmed": True,
                "message": f"Flight mode set to {target_mode}",
            }

        # MAV_CMD_DO_SET_MODE (176), base_mode=1 (MAV_MODE_FLAG_CUSTOM_MODE_ENABLED)
        success, res_name, _ = self.execute_command_and_wait_ack(
            command=176,
            p1=float(mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED),
            p2=float(mode_num),
            timeout_s=min(eff_timeout, 2.5),
            abort_event=abort_event,
        )
        if not success:
            return {
                "ok": False,
                "status": CommandStatus.COMMAND_REJECTED.value,
                "message": f"Pixhawk rejected mode {target_mode}: {res_name}",
                "confirmed": False,
            }

        deadline = time.time() + eff_timeout
        confirmed = False
        while time.time() < deadline:
            if abort_event is not None and abort_event.is_set():
                break
            cur_mode = self.get_telemetry().get("flight_mode")
            if cur_mode == target_mode:
                confirmed = True
                break
            time.sleep(0.05)

        cur_mode = self.get_telemetry().get("flight_mode")
        return {
            "ok": confirmed,
            "status": CommandStatus.STATE_CONFIRMED.value if confirmed else CommandStatus.COMMAND_TIMEOUT.value,
            "flight_mode": cur_mode,
            "mode": cur_mode,
            "custom_mode": mode_num if confirmed else self.telemetry.get("custom_mode"),
            "confirmed": confirmed,
            "message": (
                f"Flight mode {target_mode} confirmed"
                if confirmed
                else f"Mode {target_mode} not confirmed via HEARTBEAT (current={cur_mode})"
            ),
        }

    def arm(self, force: bool = False) -> bool:
        res = self.arm_motors_verified(True, force=force)
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def disarm(self, force: bool = False) -> bool:
        res = self.arm_motors_verified(False, force=force)
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def arm_motors(self, arm: bool = True, force: bool = False) -> bool:
        return self.arm(force=force) if arm else self.disarm(force=force)

    def arm_motors_verified(
        self, arm_state: bool, force: bool = False, timeout_s: float = 3.0
    ) -> Dict[str, Any]:
        action_name = "ARM" if arm_state else "DISARM"
        logger.info(f"Commanding vehicle {action_name} (force={force})")

        if arm_state and not force and (self._master is not None and not self.is_simulation):
            checklist = self.evaluate_prearm_checklist(allow_bench_lock=False)
            if not checklist["ready_to_arm"]:
                return {
                    "ok": False,
                    "status": CommandStatus.COMMAND_REJECTED.value,
                    "message": f"Pre-arm checks failed: {', '.join(checklist['failed_reasons'])}",
                    "prearm_checklist": checklist,
                    "confirmed": False,
                }

        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["armed"] = arm_state
            return {
                "ok": True,
                "status": CommandStatus.STATE_CONFIRMED.value,
                "armed": arm_state,
                "confirmed": True,
                "message": f"Motors {action_name}ED (Simulation Mode)",
            }

        p1 = 1.0 if arm_state else 0.0
        p2 = 0.0  # Never send 21196 force-arm on safety-critical arm calls unless explicitly requested
        if force and not arm_state:
            p2 = 21196.0
        success, res_name, _ = self.execute_command_and_wait_ack(
            command=400, p1=p1, p2=p2, timeout_s=timeout_s
        )
        if not success:
            return {
                "ok": False,
                "status": CommandStatus.COMMAND_REJECTED.value,
                "message": f"Pixhawk rejected {action_name}: {res_name}",
                "confirmed": False,
            }

        deadline = time.time() + 2.0
        confirmed = False
        while time.time() < deadline:
            if self.get_telemetry().get("armed") == arm_state:
                confirmed = True
                break
            time.sleep(0.05)

        return {
            "ok": confirmed,
            "status": CommandStatus.STATE_CONFIRMED.value if confirmed else CommandStatus.COMMAND_ACKNOWLEDGED.value,
            "armed": self.get_telemetry().get("armed"),
            "confirmed": confirmed,
            "message": f"Vehicle {action_name} confirmed" if confirmed else f"Vehicle {action_name} ACKed",
        }

    def takeoff(self, altitude_m: float = 10.0) -> bool:
        res = self.takeoff_verified(altitude_m)
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def takeoff_verified(self, altitude_m: float = 10.0, timeout_s: float = 4.0) -> Dict[str, Any]:
        if altitude_m <= 0.0 or altitude_m > 50.0:
            return {
                "ok": False,
                "status": CommandStatus.COMMAND_REJECTED.value,
                "message": f"Target altitude {altitude_m}m outside safety limits (0.5m - 50.0m)",
                "confirmed": False,
            }

        logger.info(f"Initiating autonomous TAKEOFF to {altitude_m}m AGL")

        if self.telemetry["flight_mode"] != "GUIDED":
            mode_res = self.set_mode_verified("GUIDED")
            if not mode_res.get("confirmed", False) and not self.is_simulation:
                return {
                    "ok": False,
                    "status": CommandStatus.COMMAND_REJECTED.value,
                    "message": "Failed to engage GUIDED mode prior to takeoff command.",
                    "confirmed": False,
                }

        if not self.telemetry["armed"]:
            arm_res = self.arm_motors_verified(True, force=False)
            if not arm_res.get("confirmed", False) and not self.is_simulation:
                return {
                    "ok": False,
                    "status": CommandStatus.COMMAND_REJECTED.value,
                    "message": "Vehicle arming failed; takeoff aborted.",
                    "confirmed": False,
                }

        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["flight_mode"] = "GUIDED"
                self.telemetry["mode"] = "GUIDED"
                self.telemetry["armed"] = True
                self.telemetry["relative_alt"] = altitude_m
                self.telemetry["altitude_m"] = altitude_m
                self.telemetry["is_in_air"] = True
                self.telemetry["is_landed"] = False
            return {
                "ok": True,
                "status": CommandStatus.STATE_CONFIRMED.value,
                "target_altitude_m": altitude_m,
                "confirmed": True,
                "message": f"Autonomous TAKEOFF initiated to {altitude_m}m (Simulation)",
            }

        success, res_name, _ = self.execute_command_and_wait_ack(
            command=22, p7=float(altitude_m), timeout_s=timeout_s
        )
        return {
            "ok": success,
            "status": CommandStatus.STATE_CONFIRMED.value if success else CommandStatus.COMMAND_REJECTED.value,
            "target_altitude_m": altitude_m,
            "confirmed": success,
            "message": f"Takeoff commanded ({res_name})",
        }

    def land(self) -> bool:
        res = self.land_verified()
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def land_verified(self, timeout_s: float = 4.0) -> Dict[str, Any]:
        logger.info("Commanding vehicle LAND")
        return self.set_mode_verified("LAND", timeout_s=timeout_s)

    def rtl(self) -> bool:
        res = self.rtl_verified()
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def rtl_verified(self, timeout_s: float = 4.0) -> Dict[str, Any]:
        logger.info("Commanding vehicle RTL")
        return self.set_mode_verified("RTL", timeout_s=timeout_s)

    def emergency_rtl(self) -> bool:
        res = self.emergency_rtl_verified()
        return res["status"] in (
            CommandStatus.STATE_CONFIRMED.value,
            CommandStatus.COMMAND_ACKNOWLEDGED.value,
        )

    def emergency_rtl_verified(self) -> Dict[str, Any]:
        logger.warning("!!! EMERGENCY RTL TRIGGERED DIRECTLY ON COMPANION !!!")
        with self._state_lock:
            self.telemetry["failsafe_flags"].append("EMERGENCY_RTL_ACTIVATED")
        return self.set_mode_verified("RTL", timeout_s=3.0)

    def command_rtl(self) -> Dict[str, Any]:
        """Engages RTL mode and confirms HEARTBEAT mode transition."""
        return self.rtl_verified(timeout_s=4.0)

    def command_land(self) -> Dict[str, Any]:
        """Engages LAND mode and confirms HEARTBEAT mode transition."""
        return self.land_verified(timeout_s=4.0)

    def command_disarm(self) -> Dict[str, Any]:
        """Commands motor disarm (non-forced)."""
        return self.arm_motors_verified(False, force=False, timeout_s=3.0)

    def command_brake(self) -> bool:
        return self.set_mode("BRAKE")

    def reposition(self, lat: float, lon: float, alt_m: float, speed_mps: float = 2.0) -> bool:
        """
        Guided reposition via ArduCopter-native SET_POSITION_TARGET_GLOBAL_INT (MSG ID 86)
        with coordinate_frame=MAV_FRAME_GLOBAL_RELATIVE_ALT_INT (6) and type_mask=0x0DF8.
        """
        if abs(lat) < 0.001 or abs(lon) < 0.001:
            logger.warning(f"[MAVLINK MUX] Ignored reposition to invalid coords ({lat}, {lon})")
            return False
        if self.telemetry.get("flight_mode") != "GUIDED":
            self.set_mode("GUIDED")
        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["lat"] = float(lat)
                self.telemetry["lon"] = float(lon)
                self.telemetry["relative_alt"] = float(alt_m)
                self.telemetry["altitude_m"] = float(alt_m)
            return True

        master = self._master
        time_boot_ms = int(time.monotonic() * 1000) & 0xFFFFFFFF
        return self._send_mav(
            master.mav.set_position_target_global_int_send,
            time_boot_ms,
            self.target_system,
            self.target_component,
            6,       # MAV_FRAME_GLOBAL_RELATIVE_ALT_INT
            0x0DF8,  # Position-only mask (ignore vel/accel/yaw)
            int(round(float(lat) * 1e7)),
            int(round(float(lon) * 1e7)),
            float(alt_m),
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
        )

    def send_body_velocity(
        self,
        vx_fwd: float,
        vy_right: float,
        vz_down: float = 0.0,
        yaw_rate_rad: float = 0.0,
    ) -> bool:
        """
        Commands body-frame velocity in GUIDED via SET_POSITION_TARGET_LOCAL_NED (MSG 84)
        with MAV_FRAME_BODY_OFFSET_NED (8), velocity-only type_mask=0b0000111111000111 (0x0FC7).
        """
        if self.is_simulation or self._master is None:
            return True
        master = self._master
        time_boot_ms = int(time.monotonic() * 1000) & 0xFFFFFFFF
        return self._send_mav(
            master.mav.set_position_target_local_ned_send,
            time_boot_ms,
            self.target_system,
            self.target_component,
            8,       # MAV_FRAME_BODY_OFFSET_NED
            0x0FC7,  # Velocity only (vx, vy, vz)
            0.0,
            0.0,
            0.0,
            float(vx_fwd),
            float(vy_right),
            float(vz_down),
            0.0,
            0.0,
            0.0,
            0.0,
            float(yaw_rate_rad),
        )

    def send_statustext(self, text: str, severity: int = 6) -> bool:
        """Broadcasts a MAVLink STATUSTEXT message (e.g., decoded QR digits) to GCS."""
        msg_text = str(text or "")[:50]
        if not msg_text:
            return False
        if self.is_simulation or self._master is None:
            with self._state_lock:
                self._statustext_deque.append({"ts": time.time(), "severity": int(severity), "text": msg_text})
            return True
        master = self._master
        return self._send_mav(
            master.mav.statustext_send,
            int(severity),
            msg_text.encode("ascii", errors="ignore")[:50],
        )

    def send_orbit(
        self,
        radius_m: float,
        velocity_mps: float = 2.0,
        lat: float = 0.0,
        lon: float = 0.0,
        alt_m: float = 5.0,
    ) -> bool:
        t_lat = float(lat) if abs(lat) > 0.001 else float(self.telemetry.get("lat", 0.0))
        t_lon = float(lon) if abs(lon) > 0.001 else float(self.telemetry.get("lon", 0.0))
        if abs(t_lat) < 0.001 or abs(t_lon) < 0.001:
            return False
        if self.telemetry.get("flight_mode") != "GUIDED":
            self.set_mode("GUIDED")
        if self.is_simulation or self._master is None:
            return True
        ok, _, _ = self.execute_command_and_wait_ack(
            command=425,
            p1=float(radius_m),
            p2=float(velocity_mps),
            p3=1.0,
            p4=0.0,
            p5=t_lat,
            p6=t_lon,
            p7=float(alt_m),
            timeout_s=2.0,
        )
        return ok

    def change_altitude(self, alt_m: float) -> bool:
        clamped = max(1.0, min(120.0, float(alt_m)))
        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["relative_alt"] = clamped
                self.telemetry["altitude_m"] = clamped
            return True
        ok, _, _ = self.execute_command_and_wait_ack(command=186, p1=clamped, p2=3.0, timeout_s=2.0)
        return ok

    def set_yaw(
        self,
        angle_deg: float,
        rate_dps: float = 25.0,
        direction: int = 1,
        is_relative: int = 0,
    ) -> bool:
        if self.is_simulation or self._master is None:
            with self._state_lock:
                self.telemetry["heading"] = float(angle_deg) % 360.0
            return True
        ok, _, _ = self.execute_command_and_wait_ack(
            command=115,
            p1=float(angle_deg),
            p2=float(rate_dps),
            p3=float(direction),
            p4=float(is_relative),
            timeout_s=2.0,
        )
        return ok

    def clear_mission(self) -> bool:
        """Clears onboard mission EEPROM and resets active verified mission state."""
        with self._state_lock:
            self.active_mission = None
            self._uploaded_waypoints = []
            self.telemetry["mission_items_count"] = 0
            self.telemetry["current_mission_seq"] = 0
            self.telemetry["current_wp_seq"] = 0
            self.telemetry["active_upload_id"] = None
        if self.is_simulation or self._master is None:
            return True
        with self._mission_op_lock:
            master = self._master
            if master is None:
                return False
            self._drain_queue(self._mission_rx_queue)
            self._send_mav(
                master.mav.mission_clear_all_send,
                self.target_system,
                self.target_component,
                0,
            )
            ack = self._wait_mission_msg(("MISSION_ACK",), timeout_s=3.0)
            return bool(ack is not None and int(ack.type) == 0)

    def start_mission(self) -> bool:
        if not self.telemetry.get("armed", False):
            self.set_mode("GUIDED")
            if not self.arm(force=False):
                return False
        self.set_current_mission_item(1)
        time.sleep(0.08)
        self.set_mode("AUTO")
        if self._master is not None and not self.is_simulation:
            self.execute_command_and_wait_ack(command=300, p1=1.0, p2=0.0, timeout_s=2.0)
        return True

    # -------------------------------------------------------------------------
    # 12-Point Pre-Arm Safety Verification Checklist
    # -------------------------------------------------------------------------

    def evaluate_prearm_checklist(self, allow_bench_lock: bool = True) -> Dict[str, Any]:
        with self._state_lock:
            t = self.get_telemetry()
            checks = []
            hb_ok = (t["heartbeat_age_s"] < 3.0) if not self.is_simulation else True
            checks.append({"name": "Heartbeat Freshness", "passed": hb_ok, "detail": f"{t['heartbeat_age_s']}s"})
            conn_ok = t["connected"]
            checks.append({"name": "MAVLink Connection", "passed": conn_ok, "detail": t["connection_state"]})
            v_ok = (t["voltage_battery"] >= 14.0 or t["battery_remaining"] >= 25) if not self.is_simulation else True
            checks.append({"name": "Battery Voltage", "passed": v_ok, "detail": f"{t['voltage_battery']}V ({t['battery_remaining']}%)"})
            i_ok = (t["current_battery"] < 3.0) if not self.is_simulation else True
            checks.append({"name": "Disarmed Standby Current", "passed": i_ok, "detail": f"{t['current_battery']}A"})
            fix_ok = (t["gps_fix_type"] >= 3) if not self.is_simulation else True
            checks.append({"name": "GPS 3D Fix", "passed": fix_ok, "detail": f"Type {t['gps_fix_type']}"})
            sat_ok = (t["satellites"] >= int(os.getenv("SKYCON_MIN_SATS", "10"))) if not self.is_simulation else True
            checks.append({"name": "Satellite Count", "passed": sat_ok, "detail": f"{t['satellites']} sats"})
            hdop_ok = (t["hdop"] <= 2.0) if not self.is_simulation else True
            checks.append({"name": "GPS HDOP Precision", "passed": hdop_ok, "detail": f"HDOP {t['hdop']}"})
            geo_ok = abs(t["lat"]) > 0.001 and abs(t["lon"]) > 0.001
            checks.append({"name": "Geodesic Position", "passed": geo_ok, "detail": f"({t['lat']:.4f}, {t['lon']:.4f})"})
            ekf_ok = t["ekf_healthy"] if not self.is_simulation else True
            checks.append({"name": "EKF Navigation Filter", "passed": ekf_ok, "detail": "HEALTHY" if ekf_ok else "UNHEALTHY"})
            rc_ok = t["rc_connected"] if not self.is_simulation else True
            checks.append({"name": "MultiLink RC Link", "passed": rc_ok, "detail": "CONNECTED" if rc_ok else "DISCONNECTED"})
            stat_ok = "FAILSAFE" not in t["system_status"].upper()
            checks.append({"name": "Autopilot Status", "passed": stat_ok, "detail": t["system_status"]})
            bench_active = not allow_bench_lock
            checks.append({"name": "Physical Arming Interlock", "passed": True, "detail": "BENCH_SAFETY_ENGAGED" if bench_active else "PHYSICAL_ARM_AUTHORIZED"})
            all_passed = all(c["passed"] for c in checks)
            failed_reasons = [c["name"] for c in checks if not c["passed"]]
            return {
                "ready_to_arm": all_passed,
                "checks": checks,
                "failed_count": len(failed_reasons),
                "failed_reasons": failed_reasons,
            }

    # -------------------------------------------------------------------------
    # Simulation Mode (When no physical Pixhawk connected on Dev PC)
    # -------------------------------------------------------------------------

    def _start_simulation(self) -> None:
        now = time.time()
        with self._state_lock:
            self.is_connected = True
            self.is_simulation = True
            self.connection_state = ConnectionState.SIMULATION
            self.last_heartbeat_time = now
            self.last_telemetry_time = now
            self.telemetry["connected"] = True
            self.telemetry["connection_state"] = ConnectionState.SIMULATION.value
            self.telemetry["heartbeat_age_s"] = 0.0
            self.telemetry["telemetry_age_s"] = 0.0
        if self._running:
            self._run_mock_simulator()

    def _run_mock_simulator(self) -> None:
        base_lat = 13.0827
        base_lon = 80.2707
        t0 = time.time()

        while self._running:
            now = time.time()
            elapsed = now - t0

            with self._state_lock:
                self.telemetry["connected"] = True
                self.telemetry["rc_connected"] = True
                self.telemetry["rc_rssi"] = 98
                self.last_heartbeat_time = now
                self.last_telemetry_time = now
                self.telemetry["battery_remaining"] = max(20, int(98 - (elapsed * 0.05)))
                self.telemetry["voltage_battery"] = round(15.2 - (elapsed * 0.005), 2)
                self.telemetry["current_battery"] = 12.4 if self.telemetry["armed"] else 0.8
                self.telemetry["battery_consumed_mah"] = round(elapsed * 4.2, 1)
                self.telemetry["gps_fix_type"] = 4
                self.telemetry["fix_type"] = 4
                self.telemetry["satellites"] = 16
                self.telemetry["satellites_visible"] = 16
                self.telemetry["hdop"] = 0.85
                self.telemetry["lat_lon_valid"] = True
                self.telemetry["gps_age_s"] = 0.0
                self.telemetry["ekf_healthy"] = True
                self.telemetry["rc_channels"] = [1500, 1500, 1500, 1500, 1800, 1500, 1500, 1000]

                if self.telemetry["armed"] and self.telemetry["flight_mode"] in ("GUIDED", "AUTO", "CIRCLE"):
                    radius = 0.00015
                    self.telemetry["lat"] = base_lat + radius * math.sin(elapsed * 0.15)
                    self.telemetry["lon"] = base_lon + radius * math.cos(elapsed * 0.15)
                    self.telemetry["ground_speed"] = 3.5
                    self.telemetry["groundspeed"] = 3.5
                    self.telemetry["heading"] = (math.degrees(elapsed * 0.15) + 90.0) % 360.0
                    self.telemetry["yaw"] = self.telemetry["heading"]
                    self.telemetry["roll"] = round(4.5 * math.sin(elapsed * 0.5), 2)
                    self.telemetry["pitch"] = round(2.0 * math.cos(elapsed * 0.4), 2)
                    if self.telemetry["relative_alt"] < 10.0:
                        self.telemetry["relative_alt"] = min(10.0, self.telemetry["relative_alt"] + 0.5)
                        self.telemetry["climb_rate"] = 0.5
                    else:
                        self.telemetry["climb_rate"] = 0.0
                    self.telemetry["is_in_air"] = True
                    self.telemetry["is_landed"] = False

                elif self.telemetry["flight_mode"] == "LAND":
                    if self.telemetry["relative_alt"] > 0.0:
                        self.telemetry["relative_alt"] = max(0.0, self.telemetry["relative_alt"] - 0.4)
                        self.telemetry["climb_rate"] = -0.4
                        self.telemetry["is_in_air"] = self.telemetry["relative_alt"] > 0.1
                        self.telemetry["is_landed"] = not self.telemetry["is_in_air"]
                    else:
                        self.telemetry["climb_rate"] = 0.0
                        self.telemetry["armed"] = False
                        self.telemetry["is_in_air"] = False
                        self.telemetry["is_landed"] = True

                elif self.telemetry["flight_mode"] == "RTL":
                    dlat = base_lat - self.telemetry["lat"]
                    dlon = base_lon - self.telemetry["lon"]
                    dist = math.hypot(dlat, dlon)
                    if dist > 0.00002:
                        self.telemetry["lat"] += dlat * 0.1
                        self.telemetry["lon"] += dlon * 0.1
                        self.telemetry["ground_speed"] = 4.0
                    else:
                        self.telemetry["ground_speed"] = 0.0
                        if self.telemetry["relative_alt"] > 0.0:
                            self.telemetry["relative_alt"] = max(0.0, self.telemetry["relative_alt"] - 0.5)
                        else:
                            self.telemetry["armed"] = False
                            self.telemetry["flight_mode"] = "LAND"

                self.telemetry["altitude_m"] = self.telemetry["relative_alt"]
                self.telemetry["relative_altitude_m"] = self.telemetry["relative_alt"]

            snapshot = self.get_telemetry()
            self._record_telemetry_history(snapshot)
            for sub in list(self._subscribers):
                try:
                    sub(snapshot)
                except Exception:
                    pass
            time.sleep(0.1)


# Singleton Instance
mavlink_mux = MavlinkMultiplexer()
