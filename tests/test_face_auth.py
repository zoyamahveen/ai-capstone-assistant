import unittest

import numpy as np

from src.vision.face_auth import FaceDetector


class TestFaceDetector(unittest.TestCase):
    """These tests exercise the real OpenCV cascade against synthetic
    in-memory frames, so they run anywhere -- no webcam required, including
    in CI (see .github/workflows/tests.yml)."""

    def setUp(self) -> None:
        self.detector = FaceDetector()

    def test_cascade_loads_successfully(self) -> None:
        self.assertFalse(self.detector._cascade.empty())

    def test_blank_color_frame_has_no_faces(self) -> None:
        blank = np.zeros((300, 300, 3), dtype="uint8")
        faces = self.detector.detect_faces(blank)
        self.assertEqual(len(faces), 0)

    def test_blank_grayscale_frame_has_no_faces(self) -> None:
        blank = np.zeros((300, 300), dtype="uint8")
        faces = self.detector.detect_faces(blank)
        self.assertEqual(len(faces), 0)

    def test_check_camera_simulate_mode_succeeds_without_hardware(self) -> None:
        result = self.detector.check_camera(simulate=True)
        self.assertTrue(result.success)
        self.assertIn("simulated", result.message.lower())


if __name__ == "__main__":
    unittest.main()
