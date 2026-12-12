"""
SKYCON ADDC 2026 — Offline Vision & QR Evaluation Benchmark

Runs VisionPipeline over either:
  1. A synthetic benchmark dataset (grass/concrete/clutter backgrounds,
     varied QR sizes, rotations, blur, and brightness), OR
  2. Recorded image directory (--images-dir) or video (--video)

Reports detection rate, decode rate, wrong-digit count, false-positive rate,
and per-stage latency / FPS.
"""

from __future__ import annotations

import argparse
import os
import random
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import qrcode

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.vision_pipeline import VisionPipeline


def _make_qr_patch(payload: str, size_px: int) -> np.ndarray:
    qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4)
    qr.add_data(payload)
    qr.make(fit=True)
    pil_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    arr = np.array(pil_img)[:, :, ::-1].copy()
    return cv2.resize(arr, (size_px, size_px), interpolation=cv2.INTER_NEAREST)


def _make_background(kind: str, w: int = 1280, h: int = 720, rng: Optional[random.Random] = None) -> np.ndarray:
    r = rng or random.Random(42)
    if kind == "grass":
        base = np.full((h, w, 3), (45, 95, 45), dtype=np.uint8)
        noise = np.random.default_rng(r.randint(0, 9999)).integers(-15, 16, (h, w, 3), dtype=np.int16)
        return np.clip(base.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    if kind == "concrete":
        base = np.full((h, w, 3), (135, 135, 135), dtype=np.uint8)
        noise = np.random.default_rng(r.randint(0, 9999)).integers(-10, 11, (h, w, 3), dtype=np.int16)
        return np.clip(base.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    # clutter
    img = np.full((h, w, 3), (95, 110, 100), dtype=np.uint8)
    for _ in range(12):
        x1, y1 = r.randint(0, w - 100), r.randint(0, h - 100)
        x2, y2 = x1 + r.randint(30, 90), y1 + r.randint(30, 90)
        color = (r.randint(50, 200), r.randint(50, 200), r.randint(50, 200))
        cv2.rectangle(img, (x1, y1), (x2, y2), color, -1)
    return img


def generate_synthetic_dataset(num_positives: int = 24, num_negatives: int = 6) -> List[Tuple[np.ndarray, Optional[str]]]:
    """Generates labeled synthetic frames (frame, expected_two_digit_or_None)."""
    rng = random.Random(2026)
    samples: List[Tuple[np.ndarray, Optional[str]]] = []
    bgs = ("grass", "concrete", "clutter")
    formats = ("{d}", "CODE:{d}", "{d[0]}-{d[1]}")

    for i in range(num_positives):
        digits = f"{(i * 7 + 13) % 90 + 10:02d}"
        payload = formats[i % len(formats)].format(d=digits)
        bg = _make_background(bgs[i % len(bgs)], rng=rng)

        qr_size = rng.choice([150, 180, 210, 240])
        patch = _make_qr_patch(payload, qr_size)

        # Place on white cardboard box top-face with generous border
        box_size = int(qr_size * 1.25)
        box = np.full((box_size, box_size, 3), (240, 240, 240), dtype=np.uint8)
        off = (box_size - qr_size) // 2
        box[off : off + qr_size, off : off + qr_size] = patch

        angle = rng.uniform(-20.0, 20.0)
        M = cv2.getRotationMatrix2D((box_size / 2, box_size / 2), angle, 1.0)
        rot_box = cv2.warpAffine(box, M, (box_size, box_size), borderValue=(60, 90, 60))

        cx = rng.randint(box_size // 2 + 80, 1280 - box_size // 2 - 80)
        cy = rng.randint(box_size // 2 + 60, 720 - box_size // 2 - 60)
        x0, y0 = cx - box_size // 2, cy - box_size // 2
        bg[y0 : y0 + box_size, x0 : x0 + box_size] = rot_box

        # Vary brightness & mild motion blur
        alpha = rng.uniform(0.80, 1.15)
        bg = np.clip(bg.astype(np.float32) * alpha, 0, 255).astype(np.uint8)
        if i % 4 == 1:
            bg = cv2.GaussianBlur(bg, (3, 3), 0.6)

        samples.append((bg, digits))

    for j in range(num_negatives):
        bg = _make_background(bgs[j % len(bgs)], rng=rng)
        samples.append((bg, None))

    return samples


def evaluate_dataset(samples: List[Tuple[np.ndarray, Optional[str]]]) -> Dict[str, Any]:
    pipeline = VisionPipeline(sweep_confirmations=1)
    positives = 0
    detected_pos = 0
    decoded_correct = 0
    wrong_digits = 0
    negatives = 0
    false_positives = 0

    t_start = time.perf_counter()
    for frame, expected in samples:
        res = pipeline.process_frame(frame, mode="sweep")
        if expected is not None:
            positives += 1
            if res.candidates:
                detected_pos += 1
            if res.digits is not None:
                if res.digits == expected:
                    decoded_correct += 1
                else:
                    wrong_digits += 1
        else:
            negatives += 1
            if res.digits is not None:
                false_positives += 1

    elapsed_s = max(1e-6, time.perf_counter() - t_start)
    stats = pipeline.get_performance_stats()
    return {
        "positives": positives,
        "negatives": negatives,
        "detection_rate": round(detected_pos / max(1, positives), 4),
        "decode_rate": round(decoded_correct / max(1, positives), 4),
        "wrong_digits": wrong_digits,
        "false_positive_rate": round(false_positives / max(1, negatives), 4),
        "overall_fps": round(len(samples) / elapsed_s, 1),
        "avg_candidate_ms": stats["avg_candidate_ms"],
        "avg_decode_ms": stats["avg_decode_ms"],
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate SKYCON VisionPipeline on synthetic or recorded frames")
    parser.add_argument("--images-dir", type=str, default=None, help="Directory of recorded frames")
    parser.add_argument("--num-pos", type=int, default=24, help="Synthetic positive frames")
    parser.add_argument("--num-neg", type=int, default=6, help="Synthetic negative clutter frames")
    args = parser.parse_args(argv)

    if args.images_dir:
        samples: List[Tuple[np.ndarray, Optional[str]]] = []
        for p in sorted(Path(args.images_dir).glob("*.*")):
            img = cv2.imread(str(p))
            if img is not None:
                samples.append((img, None))
        print(f"Loaded {len(samples)} images from {args.images_dir}")
        report = evaluate_dataset(samples)
    else:
        samples = generate_synthetic_dataset(args.num_pos, args.num_neg)
        report = evaluate_dataset(samples)

    for k, v in report.items():
        print(f"{k:22s}: {v}")

    passed = report["decode_rate"] >= 0.95 and report["wrong_digits"] == 0
    print(f"GATE RESULT           : {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
