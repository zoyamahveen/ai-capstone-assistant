# Demo Video Script

A suggested narration for a 3-4 minute screen recording of this project. Times are approximate -- pace it to however you naturally talk, this is a guide, not a stopwatch.

Suggested recording tools: OBS Studio, QuickTime (macOS), or the built-in Windows Game Bar (`Win+G`).

---

### 0:00 - 0:25 -- Intro (talking head or title card)

> "Hi, I'm `<Your Name>`, and this is my End-to-End AI Capstone -- a small assistant that authenticates you by face, understands typed or spoken commands through a rule-based dialog engine, and safely executes a whitelisted set of actions. It's three separate AI components, cleanly wired together by one orchestrator, and I want to show you how it works."

### 0:25 - 0:55 -- Architecture diagram

*Open `docs/architecture.svg` (or scroll to it in the README on GitHub).*

> "Here's the high-level design. A vision check confirms who you are, a dialog engine turns what you say into a structured intent, and a command executor safely acts on it. None of these three modules know about each other directly -- they're all coordinated by a single pipeline file, which means each one is independently reusable in a totally different project."

### 0:55 - 1:25 -- Hardware-free demo

```bash
python demo.py
```

> "Before I show the real camera version, here's the fully automated demo -- no webcam, no microphone, nothing. This is what a grader or recruiter without a webcam handy can run to see the whole pipeline work in a few seconds: simulated authentication, then ten back-to-back commands, including the safe calculator and the joke generator."

*Let it run and scroll through the output.*

### 1:25 - 2:15 -- Real camera authentication + enrollment

```bash
python cli.py --enroll "YourName"
```

> "Now let's do this for real. First, a one-time enrollment: the system captures about twenty face samples through my webcam and saves them locally -- nothing leaves my machine."

```bash
python cli.py
```

> "Now when I run the assistant normally, it trains a lightweight face-recognition model on the fly from those samples, and authenticates me by name instead of just detecting that *a* face is present."

*Show the terminal output confirming identity, then type a couple of commands -- e.g. "what's the time", "calculate 144 / 12", "tell me a joke".*

### 2:15 - 2:45 -- Safety highlight

> "One thing I want to call out specifically: the calculate command doesn't use Python's `eval()`. It walks a parsed syntax tree and only allows numbers and arithmetic operators, so there's no path to arbitrary code execution. Same idea for opening apps -- it only ever launches names from a hardcoded whitelist, never a raw shell command."

*Optionally show the relevant snippet in `command_executor.py` or the test that proves it.*

### 2:45 - 3:05 -- Bonus GUI (optional)

```bash
python gui_app.py --simulate
```

> "As a bonus, the exact same pipeline also powers a minimal desktop GUI -- same authentication, same command handling, just a different front end."

### 3:05 - 3:30 -- Wrap-up

> "All the code, tests, and docs are on GitHub at `github.com/<your-username>/<repo>` -- including a full test suite and a README that walks through the architecture, the design tradeoffs, and how to reuse any of the three components on their own. Thanks for watching."

---

**Tip for posting:** trim dead air between commands when editing, but leave the real authentication moment in full -- that's the part that proves it isn't faked.
