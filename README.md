# End-to-End AI Capstone Assistant

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Tests](https://img.shields.io/github/actions/workflow/status/<your-username>/<repo>/tests.yml?branch=main&label=tests)
![License](https://img.shields.io/badge/license-MIT-green)
![OpenCV](https://img.shields.io/badge/vision-OpenCV%20%2B%20LBPH-orange)

> A small but complete AI pipeline that **looks at you, recognizes who you are, listens to what you say, and safely does something about it.**
> Built as an internship capstone to demonstrate modular system design across three classic AI sub-fields -- computer vision, dialog/NLU, and safe automation -- glued together into one working product, not three disconnected scripts.

> **Replace `<your-username>/<repo>` above and throughout this README with your actual GitHub path once you push this.**

---

## Demo

```
$ python demo.py
```

This runs the entire pipeline end-to-end with **no webcam, no microphone, and no internet connection required** -- ideal for a grader, a recruiter, or a CI runner to see it work in under five seconds. See [Sample Run](#sample-run) below for real captured output.

---

## Architecture

<img src="docs/architecture.svg" alt="Architecture diagram: User to Vision Check to Dialog Engine to Command Executor, orchestrated by pipeline.py" width="100%">

The three AI components never talk to each other directly. Each one is a self-contained module with a clean public interface, and a single orchestrator (`src/core/pipeline.py`) wires them together. That means any one of them can be torn out and reused in a completely different project without touching the other two -- see [Reusing These Modules](#reusing-these-modules).

| Stage | Module | Responsibility |
|---|---|---|
| 1. Vision Check | `src/vision/face_auth.py` | Detects a face in the camera feed (Haar cascade) and, if any identities have been enrolled, recognizes *whose* face it is (LBPH) |
| 2. Dialog Engine | `src/dialog/dialog_engine.py` | Parses free-text input into a structured `Intent` using transparent, auditable regex rules -- no black-box model |
| 3. Command Executor | `src/executor/command_executor.py` | Turns an `Intent` into a safe, whitelisted action and a spoken/printed response |
| Orchestrator | `src/core/pipeline.py` | The only file aware of all three; exposes `authenticate()`, `enroll()`, and `handle_command()` to both the CLI and the GUI |

---

## Highlights

This project goes a step beyond a typical "face detection + chatbot" capstone in a few deliberate ways:

- **Real face *recognition*, not just detection.** Most capstones stop at drawing a box around a face. This one trains an OpenCV LBPH (Local Binary Patterns Histogram) recognizer on enrolled samples, so the system can answer "is this a known user, and which one?" -- closer to an actual authentication gate than a presence check.
- **No `eval()`, no shell execution.** The `calculate` command is powered by a hand-written AST walker that only permits numeric literals and basic arithmetic operators -- arbitrary code execution is structurally impossible, not just discouraged. The `open_app` command only ever launches binaries from a hardcoded per-OS whitelist via `subprocess.Popen` (never `shell=True`).
- **Hardware-free, fully reproducible demo.** `demo.py` runs the complete pipeline -- including a simulated face match -- with zero physical dependencies, so anyone grading this can verify it works without owning a webcam.
- **Graceful degradation everywhere.** Voice I/O, `psutil`-based system stats, and screenshots are all optional; if the relevant library or hardware isn't present, the assistant says so and keeps working instead of crashing.
- **19 unit tests**, including a test that specifically proves an injection-style "attack string" passed to `calculate` cannot execute code.

---

## Project Structure

```
ai-capstone-assistant/
├── cli.py                    # Primary entry point (terminal)
├── gui_app.py                 # Bonus: minimal Tkinter GUI, same pipeline
├── demo.py                    # Automated, hardware-free walkthrough
├── requirements.txt           # Core dependencies
├── requirements-optional.txt  # Voice + richer system-info extras
├── docs/
│   └── architecture.svg
├── data/
│   └── enrollment/             # Enrolled face samples land here (gitignored)
├── scripts/
│   └── setup.sh                # One-command venv + install + test
├── src/
│   ├── core/
│   │   └── pipeline.py         # Orchestrator -- the only cross-module file
│   ├── vision/
│   │   └── face_auth.py        # Tier 1: detection. Tier 2: LBPH recognition
│   ├── dialog/
│   │   ├── dialog_engine.py    # Rule-based NLU
│   │   ├── voice_input.py      # Optional speech-to-text wrapper
│   │   └── voice_output.py     # Optional offline text-to-speech wrapper
│   └── executor/
│       └── command_executor.py # Safe, whitelisted command execution
└── tests/                       # 19 unit tests across all three components
```

---

## Quickstart

```bash
git clone https://github.com/<your-username>/<repo>.git
cd ai-capstone-assistant

# Option A: one-line setup
bash scripts/setup.sh

# Option B: manual setup
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then try it, in order of how much hardware you have available:

```bash
# 1. No camera, no mic -- automated walkthrough
python demo.py

# 2. Real camera, detection-only (no identities enrolled yet)
python cli.py

# 3. Real camera, full identity recognition
python cli.py --enroll "YourName"     # one-time: capture ~20 face samples
python cli.py                          # now authenticates AS you, by name

# 4. Bonus minimal GUI (requires tkinter -- see note below)
python gui_app.py --simulate
```

> **GUI note:** `gui_app.py` requires Python's `tkinter` module, which ships with most desktop Python installs but isn't always present in minimal/server/sandbox environments. On Debian/Ubuntu: `sudo apt install python3-tk`. On macOS/Windows it's normally already bundled.

---

## Supported Commands

Once authenticated, talk to the assistant in plain English. The dialog engine matches these patterns case-insensitively and tolerates natural phrasing:

| Say something like... | Intent | What happens |
|---|---|---|
| "hello" / "hi" / "good morning" | `greeting` | Personalized greeting using your enrolled name |
| "who are you" / "what are you" | `identity` | Assistant introduces itself |
| "what's the time" | `time` | Current local time |
| "what's the date" | `date` | Today's date |
| "tell me a joke" | `joke` | One of five original jokes, picked at random |
| "system info" / "battery" / "cpu usage" | `system_info` | OS, machine, Python version, and (if `psutil` installed) live CPU/battery stats |
| "take a screenshot" | `screenshot` | Saves a PNG of the current screen via Pillow |
| "calculate 23 * 19" / "what is 12 + 8" | `calculate` | Safely evaluates the arithmetic expression (AST-based, no `eval`) |
| "search for AI capstone projects" | `search_web` | Opens your default browser to a search for the query |
| "open notepad" / "open calculator" | `open_app` | Launches a whitelisted local application |
| "help" / "what can you do" | `help` | Lists everything above |
| "exit" / "bye" / "quit" | `exit` | Ends the session |

Anything that doesn't match a rule falls through to a friendly "I didn't understand that, try `help`" response rather than crashing or hallucinating an answer.

---

## Face Authentication Details

**Tier 1 -- Detection (always available).** Uses OpenCV's bundled Haar cascade (`haarcascade_frontalface_default.xml` -- ships inside `opencv-python`, no download needed) to confirm *a* face is present in front of the camera. This is the fallback used until at least one identity has been enrolled.

**Tier 2 -- Recognition (after enrollment).** `cli.py --enroll "Name"` captures ~20 grayscale face crops and saves them to `data/enrollment/`. On the next authentication attempt, an LBPH (`cv2.face.LBPHFaceRecognizer_create`) model is trained on the fly from every enrolled sample and used to predict *whose* face is in frame, accepting a match below a configurable confidence threshold (lower LBPH distance = better match; default `75.0`, tunable via `FaceAuthenticator.authenticate(threshold=...)`).

**`--simulate` mode.** Every entry point accepts `--simulate`, which skips real camera/microphone access entirely and returns a synthetic success so the rest of the pipeline can be exercised, demoed, and tested without hardware. This is documented explicitly as a **demo/testing convenience, not a security bypass** -- it is never silently enabled, and the resulting transcripts always label themselves "(simulated)".

**Known limitations** (worth saying out loud, not hiding): LBPH is a lightweight, classical algorithm -- it is not state-of-the-art and is meant to demonstrate the recognition *pipeline*, not to be production-grade biometric security. It is sensitive to lighting and pose, and accuracy improves with more enrollment samples and a tuned threshold for your specific camera/environment.

---

## Voice Mode (optional)

By default the assistant reads typed input and prints text responses -- this always works, with zero extra dependencies. Voice is opt-in:

```bash
pip install -r requirements-optional.txt
python cli.py --voice --speak
```

- `--voice` listens via your microphone using `SpeechRecognition` + Google's free Web Speech API (**requires an internet connection** -- this is the one part of the project that does call out to the network, and it's clearly isolated to `src/dialog/voice_input.py`). Swapping in an offline engine like [Vosk](https://alphacephei.com/vosk/) is a one-file change.
- `--speak` uses `pyttsx3` for fully **offline** text-to-speech (no internet needed for this half).
- If these packages aren't installed, `cli.py` detects that automatically and falls back to typed input/printed output with a one-line warning -- it never crashes.

---

## Running Tests

```bash
python -m unittest discover -v -s tests
```

19 tests across all three components, including:
- Dialog engine: intent classification and entity extraction for every supported command, plus unknown-input fallback.
- Command executor: safe arithmetic evaluation, **and a dedicated test confirming an injection-style string cannot escape the sandboxed evaluator**, whitelist enforcement for `open_app`, and personalized response text.
- Face auth: cascade loading, zero-face detection on blank frames, and simulate-mode authentication without any camera hardware.

CI runs this same suite (plus `demo.py` as a smoke test) on every push via `.github/workflows/tests.yml`.

---

## Reusing These Modules

Each component was deliberately written to have zero knowledge of the other two, so any of them can be dropped into a different project on its own:

- **`src/dialog/dialog_engine.py`** -- import `DialogEngine`, call `.parse(text)`, get back an `Intent`. Useful any time you want transparent, debuggable intent classification (e.g. as a fast first-pass filter in front of a heavier ML model, or for a project where an auditable decision trail matters more than raw flexibility).
- **`src/executor/command_executor.py`** -- import `CommandExecutor`, feed it `Intent` objects from *any* source (a different NLU engine, a button click in a GUI, a webhook). The safe-arithmetic evaluator and the OS-whitelist pattern are reusable on their own too.
- **`src/vision/face_auth.py`** -- import `FaceDetector` for plain presence detection, or `FaceAuthenticator` for the full enroll/recognize loop, in any project that needs a lightweight, dependency-light face gate without pulling in a heavyweight deep-learning face-recognition library.

---

## Roadmap / Future Enhancements

- Swap the regex `DialogEngine` for a small transformer-based intent classifier while keeping the exact same `Intent` interface, so `command_executor.py` and `pipeline.py` need zero changes.
- Offline speech-to-text via Vosk, removing the one network dependency.
- A Streamlit or Flask web dashboard as a third front-end alongside the CLI and Tkinter GUI.
- Multi-user enrollment with a small SQLite index instead of filename-encoded labels.
- Dockerfile for one-command, environment-independent setup.

---

## Sample Run

Real, unedited output from `python demo.py` (simulate mode, no hardware):

```
================================================================
END-TO-END AI CAPSTONE -- AUTOMATED DEMO (simulate mode)
================================================================

[1/2] Face Authentication (simulated -- no webcam needed)
  -> Face detected (simulated -- no camera used). No enrolled identities found -- running in detection-only mode. Run `python cli.py --enroll "YourName"` to add identity verification.
  -> Authenticated as: Guest

[2/2] Dialog + Command Execution
  Guest > hello
  Assistant  > Hello Guest! How can I help you today?

  Guest > who are you
  Assistant  > I'm the rule-based assistant from this End-to-End AI Capstone -- no cloud model, just regular expressions and a bit of OpenCV.

  Guest > what's the time
  Assistant  > It's currently 07:00 PM.

  Guest > calculate 23 * 19
  Assistant  > 23 * 19 = 437

  Guest > search for AI capstone projects
  Assistant  > I'd open a search for 'AI capstone projects', but no browser is available here.

  Guest > tell me a joke
  Assistant  > I told my computer I needed a break, and now it won't stop sending me KitKat ads.

  Guest > system info
  Assistant  > OS: Linux 6.18.5 | Machine: x86_64 | Python: 3.12.3 | CPU usage: 0.0%

  Guest > open notepad
  Assistant  > Could not open notepad on this machine ([Errno 2] No such file or directory: 'gedit').

  Guest > help
  Assistant  > I understand: greetings, 'what's the time', 'what's the date', 'tell me a joke', 'system info', 'calculate <expression>', 'search for <query>', 'open <app>', 'take a screenshot', and 'exit'.

  Guest > exit
  Assistant  > Goodbye, Guest. Session closed.


================================================================
DEMO COMPLETE -- see README.md for real-camera usage (cli.py)
================================================================
```

The "search" and "open notepad" lines fail gracefully here because the machine that generated this transcript has no browser or `gedit` binary installed -- exactly the kind of edge case the executor is designed to handle without crashing, rather than a bug. On your own machine with a browser and a real app installed, those two commands will succeed normally.

---

## Known Limitations

- LBPH face recognition is a classical, lightweight algorithm intended to demonstrate a working recognition pipeline end-to-end -- it is not a production-grade biometric system and can be fooled by poor lighting, photos, or look-alikes.
- `open_app` and `screenshot` are inherently OS-dependent and best-effort; the whitelist in `command_executor.py` ships with sensible defaults for Windows/macOS/Linux but you may need to add your own app names/paths for your machine.
- Voice *input* (`--voice`) requires an internet connection (Google Web Speech API). Voice *output* (`--speak`) is fully offline.
- `gui_app.py` requires `tkinter`, which is not always preinstalled in minimal Linux environments.

---

## License

MIT -- see [LICENSE](LICENSE).

## Author

`<Your Name>` -- built as an end-to-end AI capstone project.
Feel free to open issues or PRs if you extend this for your own use.
