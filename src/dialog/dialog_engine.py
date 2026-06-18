"""
dialog_engine.py
=================
The "dialog" component of the capstone: a lightweight, fully **rule-based**
Natural Language Understanding (NLU) engine.

There is no machine learning model here on purpose. The brief for this
capstone explicitly calls for a rule-based dialog component, and a
rule-based engine has a real advantage for a project like this one: it is
completely transparent. Anyone reading this file can see *exactly* why a
given sentence was classified the way it was, with no hidden weights to
audit. That also makes this file the easiest of the three components for a
future intern to lift into a different project (see the "Reusing These
Modules" section of the README).

Design
------
Every intent is declared once, as a name mapped to a list of regular
expressions. ``DialogEngine.parse()`` walks the list top-to-bottom and
returns the first intent whose pattern matches the input, together with any
named groups it captured (e.g. the search query in "search for <X>"). Order
matters: more specific rules are placed above more general ones so that,
for example, "open the calculator and search for tax brackets" still
resolves sensibly.

Extending it
------------
To teach the assistant a new command, add one tuple to ``_RULES`` -- no
other file needs to change. The executor only needs a matching
``_handle_<intent_name>`` method (see command_executor.py).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class Intent:
    """The result of parsing one line of user input."""

    name: str
    entities: Dict[str, str] = field(default_factory=dict)
    raw_text: str = ""


class DialogEngine:
    """A transparent, regex-driven intent classifier and slot extractor."""

    # Order matters: the FIRST matching rule wins, so specific patterns
    # (e.g. "calculate ...") are listed above more general ones.
    _RULES: List[Tuple[str, List[str]]] = [
        ("exit", [r"\b(exit|quit|bye|goodbye|see you|shut down the assistant)\b"]),
        ("help", [r"\b(help|what can you do|capabilities|commands|options)\b"]),
        ("identity", [r"\b(who are you|what are you|your name)\b"]),
        ("greeting", [r"\b(hi|hello|hey|good (morning|afternoon|evening))\b"]),
        ("time", [r"\b(what'?s the time|current time|what time is it|tell me the time)\b"]),
        ("date", [r"\b(what'?s the date|today'?s date|what day is it)\b"]),
        ("joke", [r"\b(tell me a joke|make me laugh|say something funny)\b"]),
        (
            "system_info",
            [r"\b(system info|system status|machine info|battery|cpu usage|memory usage)\b"],
        ),
        ("screenshot", [r"\b(take a screenshot|capture (the )?screen)\b"]),
        (
            "calculate",
            [r"^(?:calculate|compute|what is|what'?s)\s+(?P<expr>[-+*/().\d\s]+)\??$"],
        ),
        ("search_web", [r"\b(?:search(?: for)?|google|look up)\s+(?P<query>.+)"]),
        ("open_app", [r"\b(?:open|launch|start)\s+(?P<app>[a-zA-Z ]+)"]),
    ]

    def __init__(self) -> None:
        self._compiled = [
            (name, [re.compile(pattern, re.IGNORECASE) for pattern in patterns])
            for name, patterns in self._RULES
        ]

    def parse(self, text: str) -> Intent:
        """Classify ``text`` into an :class:`Intent`.

        Returns an Intent with ``name == "unknown"`` if no rule matches,
        rather than raising -- callers should always get *something* back
        and decide how to handle an unrecognized command.
        """
        cleaned = text.strip()
        for name, patterns in self._compiled:
            for pattern in patterns:
                match = pattern.search(cleaned)
                if match:
                    entities = {
                        key: value.strip()
                        for key, value in match.groupdict().items()
                        if value
                    }
                    return Intent(name=name, entities=entities, raw_text=cleaned)
        return Intent(name="unknown", raw_text=cleaned)

    @property
    def supported_intents(self) -> List[str]:
        """Handy for building '--help' text or a GUI command palette."""
        return [name for name, _ in self._RULES]
