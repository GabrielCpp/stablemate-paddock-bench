"""What a person types who names no command of a program."""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from ostler.book import Actor, Fixture


@dataclass
class UsageArgs(Fixture):
    word: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[UsageArgs]:
        return (UsageArgs(), UsageArgs(f"w{uuid.uuid4().hex[:6]}"))
