"""What each evctl command does."""

from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Transaction
from ostler.book.dependencies import Request
from ostler.book.event import Event

from .dependencies import EVENTS_API
from .events import OrderSent
from .fixtures import ListArgs, SendArgs
from .state import Shell


class ListEvents(Action[ListArgs, Shell]):
    """A person lists the newest events. evctl reads them from the events API with the person's token."""

    accept = ListArgs
    calls = (Request(EVENTS_API, "GET", "/api/events"),)

    @staticmethod
    def reduce(a: ListArgs, s: Shell, by: Actor | None) -> Transaction:
        return Transaction(says=())


class SendOrder(Action[SendArgs, Shell]):
    """A person puts an OrderPlaced event about the order they name on the company bus."""

    accept = SendArgs
    emits = (OrderSent,)

    @staticmethod
    def reduce(a: SendArgs, s: Shell, by: Actor | None) -> Transaction:
        return Transaction(says=())

    @staticmethod
    def announces(event: type[Event], a: SendArgs, s: Shell, by: Actor | None) -> dict[str, Any] | None:
        return {"orderId": a.order}
