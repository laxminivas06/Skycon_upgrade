"""
SKYCON ADDC 2026 — Per-Run Blackbox Flight & Evidence Logger

Creates one self-contained run directory per flight/session:
  logs/runs/run_<YYYYMMDD_HHMMSS>_<id>/
    - flight.tlog        (raw MAVLink packets with 8-byte uint64 usec UTC header)
    - telemetry.csv      (10 Hz telemetry log with monotonic + UTC timestamps)
    - events.jsonl       (every decision, transition, and command as JSON-lines)
    - annotated.avi      (optional annotated video stream, initialized lazily)
    - evidence/          (QR decode & candidate evidence frames + JSON sidecars)

A background flush thread flushes buffers to disk every 1.0 second so a sudden
power cut loses at most one second of flight evidence.
"""

from __future__ import annotations

import csv
import json
import logging
import os
import struct
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import cv2  # type: ignore
except ImportError:
    cv2 = None  # pragma: no cover

logger = logging.getLogger("SkyconBlackbox")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BLACKBOX_ROOT = REPO_ROOT / "logs" / "runs"

TELEMETRY_CSV_FIELDS = [
    "monotonic_s",
    "utc_iso",
    "mode",
    "armed",
    "connected",
    "lat",
    "lon",
    "relative_alt",
    "alt_amsl",
    "vx",
    "vy",
    "vz",
    "ground_speed",
    "roll",
    "pitch",
    "yaw",
    "voltage_battery",
    "battery_remaining",
    "fix_type",
    "satellites_visible",
    "hdop",
    "current_wp_seq",
    "heartbeat_age_s",
]


class BlackboxLogger:
    """Thread-safe per-run blackbox recorder with 1 Hz disk flush."""

    def __init__(
        self,
        root_dir: Optional[os.PathLike | str] = None,
        run_id: Optional[str] = None,
        telemetry_hz: float = 10.0,
        flush_interval_s: float = 1.0,
        video_fps: float = 10.0,
    ):
        base = Path(
            root_dir
            or os.environ.get("SKYCON_BLACKBOX_DIR")
            or DEFAULT_BLACKBOX_ROOT
        )
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        short_id = (run_id or uuid.uuid4().hex[:6]).strip()
        self.run_dir = base / f"run_{stamp}_{short_id}"
        self.evidence_dir = self.run_dir / "evidence"
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.evidence_dir.mkdir(parents=True, exist_ok=True)

        self.tlog_path = self.run_dir / "flight.tlog"
        self.csv_path = self.run_dir / "telemetry.csv"
        self.events_path = self.run_dir / "events.jsonl"
        self.video_path = self.run_dir / "annotated.avi"

        self._telemetry_period_s = 1.0 / max(1.0, float(telemetry_hz))
        self._flush_interval_s = max(0.1, float(flush_interval_s))
        self._video_fps = max(1.0, float(video_fps))
        self._last_csv_mono = 0.0

        self._lock = threading.Lock()
        self._closed = False
        self._stop_event = threading.Event()

        self._tlog_fp = open(self.tlog_path, "ab", buffering=65536)
        self._csv_fp = open(self.csv_path, "a", newline="", encoding="utf-8", buffering=16384)
        self._csv_writer = csv.DictWriter(self._csv_fp, fieldnames=TELEMETRY_CSV_FIELDS)
        if self.csv_path.stat().st_size == 0:
            self._csv_writer.writeheader()
            self._csv_fp.flush()

        self._events_fp = open(self.events_path, "a", encoding="utf-8", buffering=16384)
        self._video_writer: Any = None
        self._video_size: Optional[tuple[int, int]] = None

        self.tlog_packets_written = 0
        self.csv_rows_written = 0
        self.events_written = 0
        self.evidence_frames_saved = 0

        self._flush_thread = threading.Thread(
            target=self._periodic_flush_loop,
            daemon=True,
            name=f"BlackboxFlush-{short_id}",
        )
        self._flush_thread.start()
        self.log_event("BLACKBOX_STARTED", {"run_dir": str(self.run_dir)})

    def _periodic_flush_loop(self) -> None:
        while not self._stop_event.wait(self._flush_interval_s):
            self.flush()

    @staticmethod
    def _utc_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def log_tlog(self, raw_packet: bytes, utc_us: Optional[int] = None) -> None:
        """Appends a raw MAVLink packet to flight.tlog with 8-byte big-endian usec header."""
        if not raw_packet:
            return
        ts_us = int(time.time() * 1_000_000) if utc_us is None else int(utc_us)
        header = struct.pack(">Q", ts_us)
        with self._lock:
            if self._closed:
                return
            self._tlog_fp.write(header)
            self._tlog_fp.write(raw_packet)
            self.tlog_packets_written += 1

    def log_telemetry(self, telemetry: Dict[str, Any], force: bool = False) -> bool:
        """Logs a telemetry row throttled to configured rate (default 10 Hz)."""
        now_mono = time.monotonic()
        with self._lock:
            if self._closed:
                return False
            if not force and (now_mono - self._last_csv_mono) < self._telemetry_period_s:
                return False
            self._last_csv_mono = now_mono
            row = {
                "monotonic_s": round(now_mono, 4),
                "utc_iso": self._utc_iso(),
                "mode": telemetry.get("flight_mode") or telemetry.get("mode", "UNKNOWN"),
                "armed": bool(telemetry.get("armed", False)),
                "connected": bool(telemetry.get("connected", False)),
                "lat": telemetry.get("lat", 0.0),
                "lon": telemetry.get("lon", 0.0),
                "relative_alt": telemetry.get("relative_alt", telemetry.get("altitude_m", 0.0)),
                "alt_amsl": telemetry.get("alt_amsl", telemetry.get("alt", 0.0)),
                "vx": telemetry.get("vx", 0.0),
                "vy": telemetry.get("vy", 0.0),
                "vz": telemetry.get("vz", 0.0),
                "ground_speed": telemetry.get("ground_speed", telemetry.get("groundspeed", 0.0)),
                "roll": telemetry.get("roll", 0.0),
                "pitch": telemetry.get("pitch", 0.0),
                "yaw": telemetry.get("yaw", 0.0),
                "voltage_battery": telemetry.get("voltage_battery", 0.0),
                "battery_remaining": telemetry.get("battery_remaining", 0),
                "fix_type": telemetry.get("fix_type", 0),
                "satellites_visible": telemetry.get("satellites_visible", 0),
                "hdop": telemetry.get("hdop", 99.9),
                "current_wp_seq": telemetry.get("current_wp_seq", 0),
                "heartbeat_age_s": telemetry.get("heartbeat_age_s", 999.0),
            }
            self._csv_writer.writerow(row)
            self.csv_rows_written += 1
            return True

    def log_event(self, event_type: str, data: Optional[Dict[str, Any]] = None) -> None:
        """Records a monotonic + UTC timestamped decision/transition event."""
        record = {
            "monotonic_s": round(time.monotonic(), 4),
            "utc_iso": self._utc_iso(),
            "event_type": str(event_type),
            "data": data or {},
        }
        line = json.dumps(record, default=str) + "\n"
        with self._lock:
            if self._closed:
                return
            self._events_fp.write(line)
            self.events_written += 1

    def log_annotated_frame(self, frame: Any) -> bool:
        """Writes an annotated BGR frame to annotated.avi (lazy MJPG writer)."""
        if cv2 is None or frame is None or not hasattr(frame, "shape"):
            return False
        h, w = frame.shape[:2]
        if h <= 0 or w <= 0:
            return False
        with self._lock:
            if self._closed:
                return False
            if self._video_writer is None:
                fourcc = cv2.VideoWriter_fourcc(*"MJPG")
                writer = cv2.VideoWriter(str(self.video_path), fourcc, self._video_fps, (w, h))
                if not writer.isOpened():
                    return False
                self._video_writer = writer
                self._video_size = (w, h)
            elif self._video_size != (w, h):
                frame = cv2.resize(frame, self._video_size)
            self._video_writer.write(frame)
            return True

    def save_evidence_frame(
        self,
        frame: Any,
        label: str = "qr",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[Path]:
        """Saves a PNG evidence frame and JSON sidecar inside evidence/."""
        if cv2 is None or frame is None:
            return None
        safe_label = "".join(c if (c.isalnum() or c in ("-", "_")) else "_" for c in label)[:40]
        ts_ms = int(time.time() * 1000)
        img_path = self.evidence_dir / f"{ts_ms}_{safe_label}.png"
        meta_path = self.evidence_dir / f"{ts_ms}_{safe_label}.json"

        ok = cv2.imwrite(str(img_path), frame)
        if not ok:
            return None

        payload = {
            "monotonic_s": round(time.monotonic(), 4),
            "utc_iso": self._utc_iso(),
            "label": label,
            "image_file": img_path.name,
            "metadata": metadata or {},
        }
        meta_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        with self._lock:
            self.evidence_frames_saved += 1
        self.log_event("EVIDENCE_SAVED", {"file": img_path.name, "label": label})
        return img_path

    def flush(self) -> None:
        """Flushes all open file handles to disk."""
        with self._lock:
            if self._closed:
                return
            for fp in (self._tlog_fp, self._csv_fp, self._events_fp):
                try:
                    fp.flush()
                    os.fsync(fp.fileno())
                except Exception:
                    pass

    def close(self) -> None:
        """Flushes and closes all handles cleanly."""
        self._stop_event.set()
        if self._flush_thread.is_alive():
            self._flush_thread.join(timeout=2.0)
        with self._lock:
            if self._closed:
                return
            self._closed = True
            for fp in (self._tlog_fp, self._csv_fp, self._events_fp):
                try:
                    fp.flush()
                    os.fsync(fp.fileno())
                    fp.close()
                except Exception:
                    pass
            if self._video_writer is not None:
                try:
                    self._video_writer.release()
                except Exception:
                    pass
                self._video_writer = None


def create_run_logger(**kwargs: Any) -> BlackboxLogger:
    """Convenience factory to create a new per-run BlackboxLogger."""
    return BlackboxLogger(**kwargs)
