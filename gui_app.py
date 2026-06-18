#!/usr/bin/env python3
"""
gui_app.py
==========
A minimal Tkinter GUI for the capstone pipeline.

The brief allows "a CLI or minimal GUI" -- this project ships the CLI as
the primary, fully-tested interface and this GUI as a bonus that reuses
every piece of it (CapstonePipeline, DialogEngine, CommandExecutor)
without duplicating any logic. The GUI is just a thin presentation layer.

Run:
    python gui_app.py
    python gui_app.py --simulate     # no webcam required

Note: Tkinter ships with most standard Python installers, but some Linux
distributions split it into a separate package -- if `import tkinter`
fails, install it with: sudo apt install python3-tk
"""
from __future__ import annotations

import argparse
import threading
import tkinter as tk
from tkinter import scrolledtext

import cv2
from PIL import Image, ImageTk

from src.core.pipeline import CapstonePipeline


class CapstoneGUI:
    def __init__(self, root: tk.Tk, simulate: bool = False, camera_index: int = 0) -> None:
        self.root = root
        self.root.title("End-to-End AI Capstone")
        self.root.geometry("640x680")

        self.pipeline = CapstonePipeline(camera_index=camera_index, simulate_auth=simulate)
        self.simulate = simulate
        self.cap: cv2.VideoCapture | None = None
        self._video_loop_running = False

        tk.Label(
            root, text="End-to-End AI Capstone", font=("Segoe UI", 14, "bold")
        ).pack(pady=(10, 0))

        self.video_label = tk.Label(root, bg="black", width=480, height=360)
        self.video_label.pack(pady=10)

        self.status_var = tk.StringVar(value="Not authenticated")
        tk.Label(root, textvariable=self.status_var, font=("Segoe UI", 11, "bold")).pack()

        self.auth_button = tk.Button(root, text="Authenticate", command=self.start_auth)
        self.auth_button.pack(pady=5)

        self.transcript = scrolledtext.ScrolledText(root, height=10, state="disabled", wrap="word")
        self.transcript.pack(fill="both", expand=True, padx=10, pady=10)

        entry_frame = tk.Frame(root)
        entry_frame.pack(fill="x", padx=10, pady=(0, 10))
        self.entry = tk.Entry(entry_frame, state="disabled")
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda _event: self.send_command())
        self.send_button = tk.Button(entry_frame, text="Send", state="disabled", command=self.send_command)
        self.send_button.pack(side="right", padx=(8, 0))

    # -- best-effort live preview while authenticating -----------------------------
    def _update_preview(self) -> None:
        if not self._video_loop_running or self.cap is None:
            return
        ok, frame = self.cap.read()
        if ok:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(rgb).resize((480, 360))
            photo = ImageTk.PhotoImage(image)
            self.video_label.configure(image=photo)
            self.video_label.image = photo  # keep a reference, else it gets garbage collected
        self.root.after(33, self._update_preview)

    def start_auth(self) -> None:
        self.status_var.set("Authenticating...")
        self.auth_button.config(state="disabled")
        if not self.simulate:
            self.cap = cv2.VideoCapture(0)
            self._video_loop_running = True
            self._update_preview()
        threading.Thread(target=self._run_auth, daemon=True).start()

    def _run_auth(self) -> None:
        result = self.pipeline.authenticate()
        self._video_loop_running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if result.success:
            self.status_var.set(f"Authenticated as {self.pipeline.user_name}")
            self.entry.config(state="normal")
            self.send_button.config(state="normal")
            self._log(f"[system] Authenticated as {self.pipeline.user_name}")
        else:
            self.status_var.set(f"Failed: {result.message}")
            self.auth_button.config(state="normal")

    def send_command(self) -> None:
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, tk.END)
        self._log(f"{self.pipeline.user_name}: {text}")
        response, intent_name = self.pipeline.handle_command(text)
        self._log(f"Assistant: {response}")
        if intent_name == "exit":
            self.entry.config(state="disabled")
            self.send_button.config(state="disabled")

    def _log(self, line: str) -> None:
        self.transcript.config(state="normal")
        self.transcript.insert(tk.END, line + "\n")
        self.transcript.see(tk.END)
        self.transcript.config(state="disabled")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate", action="store_true", help="Run without real camera access")
    parser.add_argument("--camera", type=int, default=0)
    args = parser.parse_args()

    root = tk.Tk()
    CapstoneGUI(root, simulate=args.simulate, camera_index=args.camera)
    root.mainloop()


if __name__ == "__main__":
    main()
