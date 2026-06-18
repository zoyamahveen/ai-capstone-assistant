#!/usr/bin/env python3
"""
demo.py
=======
A fully automated, non-interactive walkthrough of the entire pipeline --
authentication, intent parsing, and command execution -- using simulate
mode so it runs anywhere, with no webcam or microphone required. This is
the fastest way for a reviewer (or you, six months from now) to confirm
the whole project still works end to end.

    python demo.py

For the real, hardware-driven experience, use cli.py instead.
"""
from __future__ import annotations

import time

from src.core.pipeline import CapstonePipeline

SCRIPT = [
    "hello",
    "who are you",
    "what's the time",
    "calculate 23 * 19",
    "search for AI capstone projects",
    "tell me a joke",
    "system info",
    "open notepad",
    "help",
    "exit",
]


def banner(text: str) -> None:
    print("\n" + "=" * 64)
    print(text)
    print("=" * 64)


def main() -> None:
    banner("END-TO-END AI CAPSTONE -- AUTOMATED DEMO (simulate mode)")
    pipeline = CapstonePipeline(simulate_auth=True)

    print("\n[1/2] Face Authentication (simulated -- no webcam needed)")
    result = pipeline.authenticate()
    print(f"  -> {result.message}")
    print(f"  -> Authenticated as: {pipeline.user_name}")

    print("\n[2/2] Dialog + Command Execution")
    for line in SCRIPT:
        time.sleep(0.2)
        response, _intent_name = pipeline.handle_command(line)
        print(f"  {pipeline.user_name} > {line}")
        print(f"  Assistant  > {response}\n")

    banner("DEMO COMPLETE -- see README.md for real-camera usage (cli.py)")


if __name__ == "__main__":
    main()
