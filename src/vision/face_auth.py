"""
vision/face_auth.py
====================
The "vision check" component of the capstone.

Two capability tiers, both built entirely on OpenCV, with **no internet
download required at run time** -- the Haar cascade XML ships inside the
opencv-python package itself, and the LBPH recognizer trains on photos you
capture locally.

Tier 1 -- Detection-only gate (:class:`FaceDetector`)
    Confirms that *a* face is present in front of the camera. This is the
    minimum the capstone brief asks for ("a small vision check (face
    detection)") and needs zero setup.

Tier 2 -- Identity authentication (:class:`FaceAuthenticator`, recommended)
    Wraps the detector with OpenCV's LBPH recognizer (``cv2.face``, ships
    with ``opencv-contrib-python``) to verify *whose* face it is, against a
    small local gallery of photos you enroll yourself with
    ``cli.py --enroll <name>``. Nothing leaves your machine -- the "model"
    is just a folder of grayscale face crops under ``data/enrollment/``,
    retrained on the fly each run because the gallery is tiny.
    If no one has been enrolled yet, :meth:`FaceAuthenticator.authenticate`
    automatically degrades to the Tier 1 detection-only gate so the pipeline
    still works out of the box.

Simulate mode
-------------
Every camera-touching method accepts ``simulate=True``, which skips real
hardware access entirely. This exists for one reason only: so the exact
same pipeline code can be demoed and graded on a machine with no webcam (a
CI runner, a reviewer's headless VM, this very sandbox). It is loudly
logged and is **not** a production auth bypass -- see DEMO_SCRIPT.md.
"""
from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass
from typing import Dict, Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)

CASCADE_PATH = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENROLLMENT_DIR = os.path.join(_PROJECT_ROOT, "data", "enrollment")


@dataclass
class AuthResult:
    """Outcome of an authentication or enrollment attempt."""

    success: bool
    user_name: str = "Guest"
    message: str = ""
    confidence: Optional[float] = None


class FaceDetector:
    """Tier 1: presence-only face detection using a Haar cascade."""

    def __init__(self, cascade_path: str = CASCADE_PATH) -> None:
        self._cascade = cv2.CascadeClassifier(cascade_path)
        if self._cascade.empty():
            raise RuntimeError(f"Could not load Haar cascade from {cascade_path}")

    def detect_faces(self, frame: "np.ndarray"):
        """Return a list of ``(x, y, w, h)`` boxes for faces found in ``frame``.

        ``frame`` may be a BGR color image (as returned by
        ``cv2.VideoCapture.read``) or an already-grayscale image.
        """
        gray = frame if frame.ndim == 2 else cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return self._cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
        )

    def check_camera(self, camera_index: int = 0, timeout: int = 8, simulate: bool = False) -> AuthResult:
        """Open the camera and wait up to ``timeout`` seconds for any face."""
        if simulate:
            logger.info("[SIMULATE] Skipping real camera capture for detection check.")
            time.sleep(1)
            return AuthResult(success=True, message="Face detected (simulated -- no camera used).")

        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            return AuthResult(
                success=False,
                message=(
                    "Could not access the camera. Check that a webcam is connected, "
                    "isn't in use by another app, and that camera permissions are "
                    "granted. You can also pass --simulate to demo without hardware."
                ),
            )
        start = time.time()
        try:
            while time.time() - start < timeout:
                ok, frame = cap.read()
                if not ok:
                    continue
                if len(self.detect_faces(frame)) > 0:
                    return AuthResult(success=True, message="Face detected.")
        finally:
            cap.release()
        return AuthResult(success=False, message=f"No face detected within {timeout}s.")


class FaceAuthenticator:
    """Tier 2 (recommended): identity verification built on FaceDetector."""

    def __init__(self, enrollment_dir: str = ENROLLMENT_DIR) -> None:
        self.detector = FaceDetector()
        self.enrollment_dir = enrollment_dir
        os.makedirs(self.enrollment_dir, exist_ok=True)
        self._recognizer = None
        self._label_map: Dict[int, str] = {}

    @property
    def has_enrolled_users(self) -> bool:
        return any(f.endswith(".png") for f in os.listdir(self.enrollment_dir))

    # -- enrollment -----------------------------------------------------------------
    def enroll(
        self,
        user_name: str,
        camera_index: int = 0,
        samples: int = 20,
        simulate: bool = False,
    ) -> AuthResult:
        """Capture face crops for ``user_name`` and store them for training.

        Filenames follow ``{user_name}__{index}.png`` -- the double
        underscore is the separator :meth:`_train` uses to recover the
        identity label, so user names should avoid double underscores.
        """
        if simulate:
            for i in range(3):
                synthetic = (np.random.rand(200, 200) * 50).astype("uint8")
                cv2.imwrite(os.path.join(self.enrollment_dir, f"{user_name}__{i}.png"), synthetic)
            return AuthResult(
                success=True,
                user_name=user_name,
                message=f"Enrolled '{user_name}' with 3 simulated samples (no camera used).",
            )

        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            return AuthResult(success=False, message="Could not access the camera for enrollment.")

        captured = 0
        try:
            while captured < samples:
                ok, frame = cap.read()
                if not ok:
                    continue
                faces = self.detector.detect_faces(frame)
                if len(faces) == 0:
                    continue
                x, y, w, h = faces[0]
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                face_crop = cv2.resize(gray[y : y + h, x : x + w], (200, 200))
                cv2.imwrite(
                    os.path.join(self.enrollment_dir, f"{user_name}__{captured}.png"), face_crop
                )
                captured += 1
                time.sleep(0.15)
        finally:
            cap.release()

        if captured == 0:
            return AuthResult(success=False, message="No face was seen during enrollment -- try again.")
        return AuthResult(
            success=True,
            user_name=user_name,
            message=f"Captured {captured}/{samples} face samples for '{user_name}'.",
        )

    # -- training ----------------------------------------------------------------------
    def _train(self) -> None:
        samples, labels, name_to_label = [], [], {}
        next_id = 0
        for fname in sorted(os.listdir(self.enrollment_dir)):
            if not fname.endswith(".png"):
                continue
            name = fname.split("__")[0]
            if name not in name_to_label:
                name_to_label[name] = next_id
                next_id += 1
            img = cv2.imread(os.path.join(self.enrollment_dir, fname), cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            samples.append(img)
            labels.append(name_to_label[name])

        if not samples:
            raise RuntimeError("No enrollment samples found in data/enrollment/.")

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(samples, np.array(labels))
        self._recognizer = recognizer
        self._label_map = {v: k for k, v in name_to_label.items()}

    # -- authentication ------------------------------------------------------------------
    def authenticate(
        self,
        camera_index: int = 0,
        timeout: int = 8,
        simulate: bool = False,
        threshold: float = 75.0,
    ) -> AuthResult:
        """Verify there's a face, and if anyone is enrolled, verify *who* it is.

        ``threshold`` is the maximum LBPH distance (lower = better match)
        accepted as a positive identification; 75 is a reasonable default
        for a webcam-quality capstone demo, but tune it for your own
        lighting/camera if you see false accepts or rejects.
        """
        if not self.has_enrolled_users:
            result = self.detector.check_camera(camera_index, timeout, simulate)
            result.message += (
                " No enrolled identities found -- running in detection-only mode. "
                "Run `python cli.py --enroll \"YourName\"` to add identity verification."
            )
            return result

        self._train()

        if simulate:
            name = next(iter(self._label_map.values()), "Guest")
            time.sleep(1)
            return AuthResult(
                success=True, user_name=name, message=f"Identity verified as '{name}' (simulated -- no camera used)."
            )

        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            return AuthResult(success=False, message="Could not access the camera.")

        start = time.time()
        try:
            while time.time() - start < timeout:
                ok, frame = cap.read()
                if not ok:
                    continue
                faces = self.detector.detect_faces(frame)
                if len(faces) == 0:
                    continue
                x, y, w, h = faces[0]
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                face_crop = cv2.resize(gray[y : y + h, x : x + w], (200, 200))
                label, confidence = self._recognizer.predict(face_crop)
                name = self._label_map.get(label, "Unknown")
                if confidence < threshold:
                    return AuthResult(
                        success=True,
                        user_name=name,
                        confidence=confidence,
                        message=f"Identity verified as '{name}' (confidence {confidence:.1f}, lower is better).",
                    )
        finally:
            cap.release()
        return AuthResult(success=False, message="A face was seen but its identity could not be confidently verified.")
