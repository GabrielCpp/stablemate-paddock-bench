from __future__ import annotations

import uuid
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from ostler.book import Action, Actor, Event, Fixture, Rule, Transaction
from ostler.book.status import Exited

from ...viewer.model.events import OrderPlacedEvent
from ..model import Prompt


@dataclass
class SendArgs(Fixture):
    order: str | None = field(default_factory=lambda: f"o-{uuid.uuid4().hex[:12]}")

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[SendArgs]:
        return (SendArgs(),)


NO_ORDER = Rule[SendArgs, Prompt]("usage: evctl send --order ID", lambda a, s, by: a.order is None, Exited(2))


class SendOrder(Action[SendArgs, Prompt]):
    """A person puts an OrderPlaced event about the order they name on the company bus. The handler stores it like any
    other, under the id the bus gives it."""

    accept = SendArgs
    rules = (NO_ORDER,)
    emits = (OrderPlacedEvent,)

    @staticmethod
    def reduce(a: SendArgs, s: Prompt, by: Actor | None) -> Transaction:
        return Transaction(says=())

    @staticmethod
    def announces(event: type[Event], a: SendArgs, s: Prompt, by: Actor | None) -> dict[str, Any] | None:
        return {"orderId": a.order}
