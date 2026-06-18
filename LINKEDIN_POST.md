# LinkedIn Post Draft

Copy, tweak to sound like you, and post. Suggested image/video: a screen recording following `DEMO_SCRIPT.md`, or a screenshot of the architecture diagram.

---

🚀 Just wrapped up my AI capstone project for my internship, and I wanted to share it.

It's an end-to-end assistant that combines three classic AI components into one working pipeline:

🔹 **Computer Vision** -- face detection with OpenCV Haar cascades, plus an LBPH face *recognition* model trained on enrolled samples, so the system authenticates you by name rather than just confirming a face is present.

🔹 **Dialog / NLU** -- a transparent, rule-based intent classifier (regex-driven, fully auditable -- no black box) that understands natural commands like "what's the time," "calculate 23 * 19," or "tell me a joke."

🔹 **Safe Automation** -- a command executor that acts on those intents through a strict whitelist. No `eval()`, no raw shell access -- arithmetic runs through a hand-written AST evaluator and app-launching only ever touches a hardcoded list of safe binaries.

The thing I'm most proud of isn't any single piece -- it's that all three are decoupled. Each module can be lifted out and reused independently, and a single orchestrator is the only file that knows about all of them. I also built a fully automated, hardware-free demo script so anyone can see it run without a webcam, plus 19 unit tests and a GitHub Actions CI pipeline.

Tech stack: Python, OpenCV (cv2.face / LBPH), and a Tkinter GUI as a bonus front-end.

Code, architecture diagram, and a full README are on GitHub: github.com/<your-username>/<repo>

Would love feedback from anyone who's worked on similar capstone or modular-AI-system projects!

#AI #ComputerVision #Python #OpenCV #MachineLearning #SoftwareEngineering #Internship #Capstone #OpenSource

---

**Shorter alt version** (if you want something punchier):

🚀 Built an AI capstone that authenticates you by face (OpenCV + LBPH), understands natural-language commands (rule-based NLU), and safely executes them (whitelisted, no `eval()`, no shell access) -- all wired together through one clean orchestrator so every piece is independently reusable.

Hardware-free demo, 19 unit tests, CI pipeline, full docs. Code here: github.com/<your-username>/<repo>

#AI #Python #OpenCV #Internship #Capstone
