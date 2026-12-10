from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any, Iterable

from ostler.book import Actor, Fixture


@dataclass
class ListArgs(Fixture):
    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[ListArgs]:
        return (ListArgs(),)


@dataclass
class SendArgs(Fixture):
    order: str = field(default_factory=lambda: f"o-{uuid.uuid4().hex[:12]}")

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[SendArgs]:
        return (SendArgs(),)
