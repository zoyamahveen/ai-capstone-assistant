#!/usr/bin/env python3
"""
cli.py
======
Command-line entry point for the End-to-End AI Capstone pipeline:
    face authentication  ->  rule-based dialog  ->  command execution

Usage
-----
    python cli.py                      Authenticate, then chat by typing
    python cli.py --simulate           Same, but skip real camera access
                                        (handy for demos without a webcam)
    python cli.py --enroll "Alice"     Register a new face identity and exit
    python cli.py --voice              Use the microphone instead of typing
                                        (requires requirements-optional.txt)
    python cli.py --speak              Speak responses aloud
                                        (requires requirements-optional.txt)
    python cli.py --camera 1           Use a different camera device index
    python cli.py --timeout 12         Wait longer for a face before failing

Every session is also logged to session.log for reproducibility.
"""
from __future__ import annotations

import argparse
import logging
import sys

from src.core.pipeline import CapstonePipeline
from src.dialog import voice_input, voice_output

BANNER = r"""
+----------------------------------------------------------------+
|            END-TO-END AI CAPSTONE -- Modular Assistant         |
|   Face Auth  ->  Rule-Based Dialog  ->  Command Executor        |
+----------------------------------------------------------------+
"""


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.FileHandler("session.log")],
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="End-to-End AI Capstone CLI")
    parser.add_argument("--enroll", metavar="NAME", help="Enroll a new face identity and exit")
    parser.add_argument(
        "--simulate", action="store_true", help="Run without real camera access (demo/testing mode)"
    )
    parser.add_argument("--camera", type=int, default=0, help="Camera device index (default: 0)")
    parser.add_argument(
        "--timeout", type=int, default=8, help="Seconds to wait for a face before failing (default: 8)"
    )
    parser.add_argument(
        "--voice", action="store_true", help="Use the microphone for commands instead of typing"
    )
    parser.add_argument("--speak", action="store_true", help="Speak responses aloud")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    setup_logging()
    print(BANNER)

    pipeline = CapstonePipeline(camera_index=args.camera, simulate_auth=args.simulate)

    if args.enroll:
        print(f"Enrolling '{args.enroll}'... look at the camera." + (" [SIMULATED]" if args.simulate else ""))
        result = pipeline.enroll(args.enroll)
        print(("[OK] " if result.success else "[FAILED] ") + result.message)
        return

    use_voice = args.voice
    if use_voice and not voice_input.is_available():
        print(
            "--voice was requested but SpeechRecognition/PyAudio aren't installed "
            "(see requirements-optional.txt). Falling back to typed input.\n"
        )
        use_voice = False

    print("Step 1/2 -- Face Authentication")
    print(f"  Looking for a face (timeout {args.timeout}s)..." + (" [SIMULATED]" if args.simulate else ""))
    auth = pipeline.authenticate(timeout=args.timeout)
    if not auth.success:
        print(f"[FAILED] {auth.message}")
        sys.exit(1)
    print(f"[OK] {auth.message}")
    print(f"  Welcome, {pipeline.user_name}!\n")

    print("Step 2/2 -- Command Mode (type 'help' for options, 'exit' to quit)")
    while True:
        if use_voice:
            print("  Listening...")
            try:
                text = voice_input.listen()
                print(f"{pipeline.user_name} (voice) > {text}")
            except Exception as exc:
                print(f"  Could not understand audio ({exc}); please type instead.")
                text = input(f"{pipeline.user_name} > ").strip()
        else:
            try:
                text = input(f"{pipeline.user_name} > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSession ended.")
                break

        if not text:
            continue

        response, intent_name = pipeline.handle_command(text)
        print(f"Assistant: {response}")
        if args.speak:
            voice_output.speak(response)
        if intent_name == "exit":
            break


if __name__ == "__main__":
    main()
