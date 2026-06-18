"""
command_executor.py
====================
The "act" component of the capstone: turns a parsed :class:`Intent` into a
concrete action and a natural-language response.

Safety model
------------
This module **never** runs a string the user typed as a shell command, and
never calls ``eval()``. Every action is one of a small, explicitly
whitelisted set of Python functions:

* ``open_app`` only launches a binary name found in :data:`APP_WHITELIST`
  for the current OS -- the text the user typed after "open" is just a
  lookup key, never passed to a shell.
* ``calculate`` parses the expression with Python's ``ast`` module and
  walks the resulting tree by hand, evaluating only numeric literals and
  the arithmetic operators in :data:`SAFE_OPERATORS`. Anything else
  (names, function calls, attribute access, imports...) raises before any
  evaluation happens.
* ``search_web`` and ``open_app`` for a browser use the standard
  ``webbrowser`` module, which just asks the OS to open a URL/app -- it
  cannot run arbitrary code either.

This keeps the executor genuinely safe to hand to a future intern (or a
recruiter trying it out) without worrying it could be turned into a remote
code execution vector.
"""
from __future__ import annotations

import ast
import datetime
import operator
import platform
import random
import subprocess
import webbrowser
from urllib.parse import quote_plus

from src.dialog.dialog_engine import Intent

# Per-OS whitelist of (display name -> real launch command). Extend this
# dict to teach `open_app` about more software; nothing else needs to
# change.
APP_WHITELIST = {
    "Windows": {"notepad": "notepad", "calculator": "calc", "paint": "mspaint"},
    "Darwin": {"notepad": "TextEdit", "calculator": "Calculator", "paint": "Preview"},
    "Linux": {"notepad": "gedit", "calculator": "gnome-calculator", "paint": "gimp"},
}

# Restricted operator set used by the safe arithmetic evaluator below.
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

JOKES = [
    "I told my computer I needed a break, and now it won't stop sending me KitKat ads.",
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "There are 10 kinds of people: those who understand binary, and those who don't.",
    "I'd tell you a UDP joke, but you might not get it.",
    "Why did the face-recognition model bring an umbrella? It heard there was a chance of false negatives.",
]


class CommandExecutor:
    """Maps :class:`Intent` objects to safe actions and reply strings."""

    def __init__(self, user_name: str = "Guest") -> None:
        self.user_name = user_name

    def execute(self, intent: Intent) -> str:
        handler = getattr(self, f"_handle_{intent.name}", self._handle_unknown)
        try:
            return handler(intent)
        except Exception as exc:  # never let a bad command crash the session
            return f"Something went wrong handling that ({exc})."

    # -- conversational intents -------------------------------------------------
    def _handle_greeting(self, intent: Intent) -> str:
        return f"Hello {self.user_name}! How can I help you today?"

    def _handle_identity(self, intent: Intent) -> str:
        return (
            "I'm the rule-based assistant from this End-to-End AI Capstone -- "
            "no cloud model, just regular expressions and a bit of OpenCV."
        )

    def _handle_help(self, intent: Intent) -> str:
        return (
            "I understand: greetings, 'what's the time', 'what's the date', "
            "'tell me a joke', 'system info', 'calculate <expression>', "
            "'search for <query>', 'open <app>', 'take a screenshot', and 'exit'."
        )

    def _handle_exit(self, intent: Intent) -> str:
        return f"Goodbye, {self.user_name}. Session closed."

    def _handle_unknown(self, intent: Intent) -> str:
        return "Sorry, I didn't quite catch that. Type 'help' to see what I can do."

    # -- small utilities ----------------------------------------------------------
    def _handle_time(self, intent: Intent) -> str:
        return f"It's currently {datetime.datetime.now().strftime('%I:%M %p')}."

    def _handle_date(self, intent: Intent) -> str:
        return f"Today is {datetime.datetime.now().strftime('%A, %d %B %Y')}."

    def _handle_joke(self, intent: Intent) -> str:
        return random.choice(JOKES)

    def _handle_system_info(self, intent: Intent) -> str:
        info = [
            f"OS: {platform.system()} {platform.release()}",
            f"Machine: {platform.machine()}",
            f"Python: {platform.python_version()}",
        ]
        try:
            import psutil  # optional dependency, see requirements-optional.txt

            info.append(f"CPU usage: {psutil.cpu_percent(interval=0.2)}%")
            battery = psutil.sensors_battery()
            if battery is not None:
                info.append(f"Battery: {battery.percent}%")
        except ImportError:
            info.append("(install psutil for live CPU/battery stats)")
        return " | ".join(info)

    def _handle_screenshot(self, intent: Intent) -> str:
        try:
            from PIL import ImageGrab

            filename = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            ImageGrab.grab().save(filename)
            return f"Screenshot saved to {filename}."
        except Exception as exc:
            return f"Couldn't take a screenshot on this system ({exc})."

    # -- safe arithmetic ------------------------------------------------------------
    def _handle_calculate(self, intent: Intent) -> str:
        expr = intent.entities.get("expr", "").strip()
        if not expr:
            return "What would you like me to calculate?"
        try:
            result = self._safe_eval(expr)
            return f"{expr} = {result}"
        except Exception:
            return "I couldn't evaluate that. Try something like 'calculate 12 * 7'."

    def _safe_eval(self, expr: str):
        """Evaluate a numeric expression without ever calling eval()."""
        tree = ast.parse(expr, mode="eval").body
        return self._eval_node(tree)

    def _eval_node(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return SAFE_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](self._eval_node(node.operand))
        raise ValueError(f"unsupported expression element: {ast.dump(node)}")

    # -- whitelisted system actions ------------------------------------------------
    def _handle_search_web(self, intent: Intent) -> str:
        query = intent.entities.get("query", "").strip()
        if not query:
            return "What would you like me to search for?"
        url = f"https://www.google.com/search?q={quote_plus(query)}"
        try:
            opened = webbrowser.open(url)
        except Exception:
            opened = False
        if opened:
            return f"Opening a search for '{query}' in your browser."
        return f"I'd open a search for '{query}', but no browser is available here."

    def _handle_open_app(self, intent: Intent) -> str:
        app = intent.entities.get("app", "").strip().lower()
        table = APP_WHITELIST.get(platform.system(), {})
        if app not in table:
            available = ", ".join(table.keys()) or "none configured for this OS"
            return f"'{app}' isn't in my whitelist of safe apps. Available: {available}."
        try:
            subprocess.Popen([table[app]])
            return f"Opening {app}..."
        except Exception as exc:
            return f"Could not open {app} on this machine ({exc})."
