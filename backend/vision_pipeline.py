"""
SKYCON ADDC 2026 — Unified Vision Pipeline, Visual Servoing & Tolerant QR Decoder

Staged architecture tuned for Raspberry Pi 4:
  1. Cheap candidate box detector on downscaled frame (target >= 10 FPS)
  2. Staged QR decoder on full-resolution ROI crops (cheap raw -> CLAHE/sharpen -> Otsu -> warp)
     using WeChatQRCode if available with automatic cv2.QRCodeDetector fallback
  3. Tolerant 2-digit payload parser (always logs raw payload; never guesses silently)
  4. Sweep (2 consistent reads) & Hover (~1s majority vote) confirmation
  5. Body-frame PD visual servoing controller with deadband & speed limits
  6. Per-stage FPS/latency telemetry & Pi thermal throttle monitor
"""

from __future__ import annotations

import collections
import logging
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, Deque, Dict, List, Optional, Tuple

import cv2
import numpy as np

from backend.qr_detector import WeChatQRDetector

logger = logging.getLogger("VisionPipeline")


@dataclass
class BoxCandidate:
    bbox_full: Tuple[int, int, int, int]  # (x, y, w, h) in full-res pixels
    center_px: Tuple[float, float]
    offset_x_norm: float  # [-1, 1] (+right)
    offset_y_norm: float  # [-1, 1] (+down)
    score: float


@dataclass
class ParsedQrPayload:
    raw_payload: str
    digits: Optional[str]
    ambiguous: bool
    reason: str = ""


@dataclass
class VisionFrameResult:
    candidates: List[BoxCandidate]
    raw_payload: Optional[str] = None
    digits: Optional[str] = None
    ambiguous: bool = False
    confirmed_digits: Optional[str] = None
    servo_cmd: Optional[Tuple[float, float]] = None
    candidate_ms: float = 0.0
    decode_ms: float = 0.0


def parse_tolerant_two_digits(raw_payload: Optional[str]) -> ParsedQrPayload:
    """
    Extracts two digits from any decoded QR string without guessing silently.
    Examples accepted: "48", "CODE:48", "QR-07", "4-8", "4 8".
    Ambiguous strings ("1234", "12 and 34", "ABC") return digits=None, ambiguous=True.
    """
    if raw_payload is None:
        return ParsedQrPayload(raw_payload="", digits=None, ambiguous=False, reason="empty")

    text = str(raw_payload).strip()
    if not text:
        return ParsedQrPayload(raw_payload="", digits=None, ambiguous=False, reason="empty")

    if re.fullmatch(r"\d{2}", text):
        return ParsedQrPayload(raw_payload=text, digits=text, ambiguous=False, reason="exact_2d")

    two_digit_groups = re.findall(r"(?<!\d)\d{2}(?!\d)", text)
    all_digit_runs = re.findall(r"\d+", text)
    if len(two_digit_groups) == 1 and len(all_digit_runs) == 1:
        return ParsedQrPayload(
            raw_payload=text,
            digits=two_digit_groups[0],
            ambiguous=False,
            reason="embedded_2d",
        )

    single_digits = re.findall(r"\d", text)
    if len(single_digits) == 2 and len(two_digit_groups) == 0:
        return ParsedQrPayload(
            raw_payload=text,
            digits="".join(single_digits),
            ambiguous=False,
            reason="separated_2d",
        )

    return ParsedQrPayload(
        raw_payload=text,
        digits=None,
        ambiguous=True,
        reason=f"ambiguous_digit_count ({len(single_digits)} digits in {text!r})",
    )


def read_pi_temperature_c() -> Optional[float]:
    """Reads Raspberry Pi SoC temperature (°C) if available."""
    tz = "/sys/class/thermal/thermal_zone0/temp"
    if os.path.exists(tz):
        try:
            with open(tz, "r", encoding="utf-8") as fp:
                return round(float(fp.read().strip()) / 1000.0, 1)
        except Exception:
            pass
    try:
        out = subprocess.check_output(["vcgencmd", "measure_temp"], timeout=0.5, text=True)
        m = re.search(r"temp=([\d.]+)", out)
        if m:
            return float(m.group(1))
    except Exception:
        pass
    return None


class VisualServoController:
    """Body-frame PD visual servoing controller with deadband and speed clamp."""

    def __init__(
        self,
        kp: float = 0.85,
        kd: float = 0.15,
        deadband_norm: float = 0.06,
        max_speed_mps: float = 0.8,
    ):
        self.kp = float(kp)
        self.kd = float(kd)
        self.deadband_norm = float(deadband_norm)
        self.max_speed_mps = float(max_speed_mps)
        self._prev_err: Optional[Tuple[float, float, float]] = None  # (ox, oy, ts)

    def reset(self) -> None:
        self._prev_err = None

    def compute_velocity(self, offset_x_norm: float, offset_y_norm: float) -> Tuple[float, float]:
        """Returns (vx_fwd, vy_right) in m/s to center target under camera."""
        now = time.monotonic()
        if abs(offset_x_norm) < self.deadband_norm and abs(offset_y_norm) < self.deadband_norm:
            self._prev_err = (offset_x_norm, offset_y_norm, now)
            return 0.0, 0.0

        dx, dy = 0.0, 0.0
        if self._prev_err is not None:
            px, py, pts = self._prev_err
            dt = max(0.02, now - pts)
            dx = (offset_x_norm - px) / dt
            dy = (offset_y_norm - py) / dt
        self._prev_err = (offset_x_norm, offset_y_norm, now)

        # Camera +y (down in image) -> target behind -> negative fwd; -y (up in image) -> fly forward (+vx)
        vx = -(self.kp * offset_y_norm + self.kd * dy)
        vy = self.kp * offset_x_norm + self.kd * dx
        vx = max(-self.max_speed_mps, min(self.max_speed_mps, vx))
        vy = max(-self.max_speed_mps, min(self.max_speed_mps, vy))
        return round(vx, 3), round(vy, 3)


class VisionPipeline:
    """Unified staged candidate + full-res QR decode pipeline."""

    def __init__(
        self,
        downscale_width: int = 320,
        sweep_confirmations: int = 2,
        hover_window_s: float = 1.0,
        roi_padding_ratio: float = 0.30,
    ):
        self.downscale_width = int(downscale_width)
        self.sweep_confirmations = int(sweep_confirmations)
        self.hover_window_s = float(hover_window_s)
        self.roi_padding_ratio = float(roi_padding_ratio)

        self._qr_engine = WeChatQRDetector()
        self._cv_qr = cv2.QRCodeDetector()
        self.servo = VisualServoController()

        # Temporal confirmation state
        self._sweep_streak_code: Optional[str] = None
        self._sweep_streak_count: int = 0
        self._hover_votes: Deque[Tuple[float, str]] = collections.deque(maxlen=60)

        # Performance telemetry
        self._cand_times_ms: Deque[float] = collections.deque(maxlen=60)
        self._decode_times_ms: Deque[float] = collections.deque(maxlen=60)
        self._frame_timestamps: Deque[float] = collections.deque(maxlen=60)
        self._decode_timestamps: Deque[float] = collections.deque(maxlen=60)

    def reset_confirmation(self) -> None:
        self._sweep_streak_code = None
        self._sweep_streak_count = 0
        self._hover_votes.clear()
        self.servo.reset()

    def detect_candidates_fast(self, frame: np.ndarray) -> List[BoxCandidate]:
        """Cheap candidate generator running on a downscaled frame."""
        if frame is None or frame.size == 0:
            return []

        h_full, w_full = frame.shape[:2]
        scale = min(1.0, self.downscale_width / max(1, w_full))
        if scale < 1.0:
            small = cv2.resize(
                frame,
                (max(16, int(w_full * scale)), max(16, int(h_full * scale))),
                interpolation=cv2.INTER_AREA,
            )
        else:
            small = frame

        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY) if small.ndim == 3 else small
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 3
        )
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        sh, sw = gray.shape[:2]
        frame_area = float(sw * sh)
        inv_scale = 1.0 / scale
        candidates: List[BoxCandidate] = []

        for cnt in contours:
            area = cv2.contourArea(cnt)
            ratio = area / max(1.0, frame_area)
            if ratio < 0.002 or ratio > 0.70:
                continue
            peri = cv2.arcLength(cnt, True)
            approx = cv2.approxPolyDP(cnt, 0.04 * peri, True)
            if len(approx) < 4 or len(approx) > 6:
                continue

            x, y, bw, bh = cv2.boundingRect(cnt)
            aspect = bw / max(1.0, float(bh))
            if aspect < 0.55 or aspect > 1.85:
                continue

            roi = gray[y : y + bh, x : x + bw]
            std_val = float(np.std(roi)) if roi.size > 0 else 0.0
            score = min(1.0, (0.45 if len(approx) == 4 else 0.30) + min(0.55, std_val / 110.0))

            fx = max(0, int(x * inv_scale))
            fy = max(0, int(y * inv_scale))
            fw = min(w_full - fx, max(1, int(bw * inv_scale)))
            fh = min(h_full - fy, max(1, int(bh * inv_scale)))
            cx = fx + fw / 2.0
            cy = fy + fh / 2.0
            ox = (cx - w_full / 2.0) / max(1.0, w_full / 2.0)
            oy = (cy - h_full / 2.0) / max(1.0, h_full / 2.0)

            candidates.append(
                BoxCandidate(
                    bbox_full=(fx, fy, fw, fh),
                    center_px=(cx, cy),
                    offset_x_norm=round(ox, 4),
                    offset_y_norm=round(oy, 4),
                    score=round(score, 3),
                )
            )

        candidates.sort(key=lambda c: c.score, reverse=True)
        return candidates[:5]

    def _decode_raw_text(self, img: np.ndarray, allow_heavy: bool = True) -> Optional[str]:
        """Attempts fast raw QR decode first, then heavy CLAHE/Otsu/upscale stages."""
        if img is None or img.size == 0 or min(img.shape[:2]) < 20:
            return None

        # Stage 1 (cheap): direct WeChatQR or OpenCV QRCodeDetector
        if getattr(self._qr_engine, "wechat_detector", None) is not None:
            try:
                texts, _ = self._qr_engine.wechat_detector.detectAndDecode(img)
                for t in texts or ():
                    if t and str(t).strip():
                        return str(t).strip()
            except Exception:
                pass

        try:
            text, _, _ = self._cv_qr.detectAndDecode(img)
            if text and text.strip():
                return text.strip()
        except Exception:
            pass

        if not allow_heavy:
            return None

        # Stage 2 (heavy): full-res gray + CLAHE + sharpen + upscale if small
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
        h, w = gray.shape[:2]
        if min(h, w) < 220:
            gray = cv2.resize(gray, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)

        clahe = cv2.createCLAHE(clipLimit=2.8, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        sharpened = cv2.filter2D(enhanced, -1, kernel)

        for variant in (enhanced, sharpened):
            try:
                text, _, _ = self._cv_qr.detectAndDecode(variant)
                if text and text.strip():
                    return text.strip()
            except Exception:
                pass

        # Stage 3: Otsu thresholding
        _, otsu = cv2.threshold(cv2.GaussianBlur(enhanced, (3, 3), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        try:
            text, _, _ = self._cv_qr.detectAndDecode(otsu)
            if text and text.strip():
                return text.strip()
        except Exception:
            pass

        return None

    def decode_qr_staged(self, frame: np.ndarray, candidates: List[BoxCandidate]) -> Optional[str]:
        """Decodes QR from full-res candidate ROIs first; falls back to full frame."""
        h_full, w_full = frame.shape[:2]
        for cand in candidates[:3]:
            x, y, w, h = cand.bbox_full
            pad_x = int(w * self.roi_padding_ratio)
            pad_y = int(h * self.roi_padding_ratio)
            x0 = max(0, x - pad_x)
            y0 = max(0, y - pad_y)
            x1 = min(w_full, x + w + pad_x)
            y1 = min(h_full, y + h + pad_y)
            crop = frame[y0:y1, x0:x1]
            decoded = self._decode_raw_text(crop, allow_heavy=True)
            if decoded:
                return decoded

        # Cheap full-frame fallback (never run heavy full-frame unless candidates absent)
        return self._decode_raw_text(frame, allow_heavy=(len(candidates) == 0))

    def _update_confirmation(self, digits: str, mode: str) -> Optional[str]:
        now = time.monotonic()
        if mode == "hover":
            self._hover_votes.append((now, digits))
            cutoff = now - self.hover_window_s
            while self._hover_votes and self._hover_votes[0][0] < cutoff:
                self._hover_votes.popleft()
            counts = collections.Counter(code for _, code in self._hover_votes)
            best_code, best_cnt = counts.most_common(1)[0]
            if best_cnt >= 2:
                return best_code
            return None

        # Default: sweep mode (accept after N consistent reads)
        if self._sweep_streak_code == digits:
            self._sweep_streak_count += 1
        else:
            self._sweep_streak_code = digits
            self._sweep_streak_count = 1
        if self._sweep_streak_count >= self.sweep_confirmations:
            return digits
        return None

    def process_frame(self, frame: np.ndarray, mode: str = "sweep") -> VisionFrameResult:
        """Runs candidate detection + staged QR decode + confirmation + servoing."""
        t0 = time.perf_counter()
        candidates = self.detect_candidates_fast(frame)
        t_cand = (time.perf_counter() - t0) * 1000.0
        self._cand_times_ms.append(t_cand)
        self._frame_timestamps.append(time.monotonic())

        servo_cmd = (
            self.servo.compute_velocity(candidates[0].offset_x_norm, candidates[0].offset_y_norm)
            if candidates
            else None
        )

        raw_payload: Optional[str] = None
        parsed: Optional[ParsedQrPayload] = None
        confirmed: Optional[str] = None
        t_dec = 0.0

        # Decode when a candidate is present or periodically
        if candidates or (len(self._frame_timestamps) % 2 == 0):
            td0 = time.perf_counter()
            raw_payload = self.decode_qr_staged(frame, candidates)
            t_dec = (time.perf_counter() - td0) * 1000.0
            self._decode_times_ms.append(t_dec)
            self._decode_timestamps.append(time.monotonic())

            if raw_payload:
                parsed = parse_tolerant_two_digits(raw_payload)
                if parsed.digits is not None:
                    confirmed = self._update_confirmation(parsed.digits, mode=mode)

        return VisionFrameResult(
            candidates=candidates,
            raw_payload=raw_payload,
            digits=parsed.digits if parsed else None,
            ambiguous=parsed.ambiguous if parsed else False,
            confirmed_digits=confirmed,
            servo_cmd=servo_cmd,
            candidate_ms=round(t_cand, 2),
            decode_ms=round(t_dec, 2),
        )

    def get_performance_stats(self) -> Dict[str, Any]:
        """Returns measured FPS, per-stage latencies, and Pi thermal status."""
        def _fps(ts_dq: Deque[float]) -> float:
            if len(ts_dq) < 2:
                return 0.0
            dt = ts_dq[-1] - ts_dq[0]
            return round((len(ts_dq) - 1) / dt, 1) if dt > 1e-4 else 0.0

        avg_cand_ms = round(sum(self._cand_times_ms) / len(self._cand_times_ms), 2) if self._cand_times_ms else 0.0
        avg_dec_ms = round(sum(self._decode_times_ms) / len(self._decode_times_ms), 2) if self._decode_times_ms else 0.0
        temp_c = read_pi_temperature_c()
        return {
            "candidate_fps": _fps(self._frame_timestamps),
            "decode_fps": _fps(self._decode_timestamps),
            "avg_candidate_ms": avg_cand_ms,
            "avg_decode_ms": avg_dec_ms,
            "budget_ok": (avg_cand_ms <= 100.0),
            "cpu_temp_c": temp_c,
            "thermal_warning": (temp_c is not None and temp_c >= 75.0),
        }
