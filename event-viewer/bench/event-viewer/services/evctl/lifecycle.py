"""What a person types at a prompt, in the one situation evctl knows."""

from __future__ import annotations

from datetime import date

from ostler.book import Axes, Scene

from ..shared.cast import ALICE
from .model import Prompt
from .send.action import SendArgs
from .send.command import Send
from .usage.action import UsageArgs
from .usage.command import Usage

MATRICES = (
    Axes[Prompt](
        "prompt", date(2026, 12, 3), (Scene("at the prompt", "a person has evctl and a token", lambda today: ()),),
        {"send an order": lambda m: Send(SendArgs(), by=ALICE),
         "send an empty order id": lambda m: Send(SendArgs(order=""), by=ALICE),
         "send no order id": lambda m: Send(SendArgs(order=None), by=ALICE),
         "type evctl alone": lambda m: Usage(UsageArgs()), "type an unknown command": lambda m: Usage(UsageArgs("lst"))},
        lambda model: "at the prompt",
        state_of=lambda model, entity: "at the prompt",
    ),
)
