"""
core/pipeline.py
=================
The orchestrator -- the only file in this project that knows about all
three independent components:

    FaceAuthenticator  -->  DialogEngine  -->  CommandExecutor

Keeping that wiring in one small class is the point of the "modular
design" requirement in the brief: ``dialog_engine.py`` doesn't import
anything from ``vision/``, ``command_executor.py`` doesn't import anything
from ``vision/`` either, and ``face_auth.py`` doesn't know dialog or
execution exist. A future intern building an unrelated project (say, a
smart-home controller) can import just ``dialog_engine.py`` and
``command_executor.py``, write their own intents/handlers, and never touch
a line of computer-vision code -- or do the reverse and reuse
``face_auth.py`` as a standalone "is someone there / who is this" check in
a project that has no dialog component at all.
"""
from __future__ import annotations

import logging
from typing import Tuple

from src.dialog.dialog_engine import DialogEngine
from src.executor.command_executor import CommandExecutor
from src.vision.face_auth import AuthResult, FaceAuthenticator

logger = logging.getLogger(__name__)


class CapstonePipeline:
    """End-to-end pipeline: authenticate -> parse -> execute."""

    def __init__(self, camera_index: int = 0, simulate_auth: bool = False) -> None:
        self.camera_index = camera_index
        self.simulate_auth = simulate_auth

        self.authenticator = FaceAuthenticator()
        self.dialog_engine = DialogEngine()
        self.executor: CommandExecutor | None = None

        self.user_name = "Guest"
        self.authenticated = False

    def authenticate(self, timeout: int = 8) -> AuthResult:
        """Run the face-authentication step. Builds the executor with the
        verified user's name on success so responses can be personalized."""
        result = self.authenticator.authenticate(
            camera_index=self.camera_index, timeout=timeout, simulate=self.simulate_auth
        )
        logger.info("Authentication attempt: success=%s message=%s", result.success, result.message)
        if result.success:
            self.authenticated = True
            self.user_name = result.user_name
            self.executor = CommandExecutor(user_name=self.user_name)
        return result

    def enroll(self, name: str, samples: int = 20) -> AuthResult:
        """Register a new face identity for future authentication."""
        return self.authenticator.enroll(
            name, camera_index=self.camera_index, samples=samples, simulate=self.simulate_auth
        )

    def handle_command(self, text: str) -> Tuple[str, str]:
        """Parse + execute one line of (typed or transcribed) user input.

        Returns ``(response_text, intent_name)`` -- callers (CLI/GUI) use
        ``intent_name == "exit"`` to know when to end the session.
        """
        if not self.authenticated or self.executor is None:
            return "Access denied. Please authenticate first.", "denied"
        intent = self.dialog_engine.parse(text)
        response = self.executor.execute(intent)
        logger.info("Command: %r -> intent=%s response=%r", text, intent.name, response)
        return response, intent.name
