from __future__ import annotations

from datetime import date

from ostler.book import Axes, Scene

from ..commands import List, Send
from .fixtures import ListArgs, SendArgs
from .state import Shell, stage

MATRICES = (
    Axes[Shell]("shell", date(2026, 12, 8), (Scene("ready", "nothing to set up", lambda today: ()),),
                {"list": lambda m: List(ListArgs()), "send": lambda m: Send(SendArgs())}, stage, state_of=lambda m, _: stage(m)),
)
