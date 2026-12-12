"""
Phase 5 Vision Pipeline, Visual Servoing & Tolerant QR Tests:
1. Tolerant 2-digit payload parser (exact, prefixed, separated, ambiguous rejection)
2. VisualServoController deadband, directionality, and speed clamping
3. Confirmation rules (2 consistent reads in sweep; majority vote in hover)
4. Synthetic dataset benchmark (>= 95% decode rate, 0 wrong digits)
"""

from __future__ import annotations

import unittest

from backend.vision_pipeline import (
    VisionPipeline,
    VisualServoController,
    parse_tolerant_two_digits,
)
from tools.vision_eval import evaluate_dataset, generate_synthetic_dataset


class TestPhase5VisionPipeline(unittest.TestCase):
    def test_tolerant_two_digit_parser(self) -> None:
        self.assertEqual(parse_tolerant_two_digits("48").digits, "48")
        self.assertEqual(parse_tolerant_two_digits("CODE:07").digits, "07")
        self.assertEqual(parse_tolerant_two_digits("4-8").digits, "48")
        self.assertEqual(parse_tolerant_two_digits("4 8").digits, "48")

        amb = parse_tolerant_two_digits("1234")
        self.assertIsNone(amb.digits)
        self.assertTrue(amb.ambiguous)
        self.assertEqual(amb.raw_payload, "1234")

        amb2 = parse_tolerant_two_digits("NO_DIGITS")
        self.assertIsNone(amb2.digits)
        self.assertTrue(amb2.ambiguous)

    def test_visual_servo_deadband_and_clamp(self) -> None:
        servo = VisualServoController(kp=1.0, kd=0.0, deadband_norm=0.06, max_speed_mps=0.7)
        self.assertEqual(servo.compute_velocity(0.02, -0.03), (0.0, 0.0))

        # Target in upper-right quadrant (ox > 0, oy < 0) -> fly forward (+vx) and right (+vy)
        vx, vy = servo.compute_velocity(0.9, -0.9)
        self.assertEqual(vx, 0.7)
        self.assertEqual(vy, 0.7)

    def test_sweep_and_hover_confirmation_rules(self) -> None:
        vp = VisionPipeline(sweep_confirmations=2, hover_window_s=1.0)
        self.assertIsNone(vp._update_confirmation("42", mode="sweep"))
        self.assertEqual(vp._update_confirmation("42", mode="sweep"), "42")

        vp.reset_confirmation()
        self.assertIsNone(vp._update_confirmation("19", mode="hover"))
        self.assertEqual(vp._update_confirmation("19", mode="hover"), "19")

    def test_synthetic_eval_meets_95_pct_decode_with_zero_wrong_digits(self) -> None:
        samples = generate_synthetic_dataset(num_positives=20, num_negatives=4)
        report = evaluate_dataset(samples)
        self.assertGreaterEqual(report["decode_rate"], 0.95, f"Decode rate too low: {report}")
        self.assertEqual(report["wrong_digits"], 0)
        self.assertEqual(report["false_positive_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
