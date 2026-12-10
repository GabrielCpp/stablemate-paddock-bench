"""What a reader's call and a bus event do to the stored events."""

from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Arrange, Create, Show

from ostler.book.dependencies import Request

from .dependencies import JWKS, SHOW_EVENT_DETAIL, SIGN_IN
from .events import OrderPlacedEvent
from .records import EventRecord, Listing, Row
from .rules import SIGN_IN_DOWN
from .state import EventLog

LIMIT = 50


class StoreEvent(Action[EventRecord, EventLog]):
    """The handler stores an event it took off its queue."""

    accept = EventRecord

    @staticmethod
    def reduce(a: EventRecord, s: EventLog, by: Actor | None) -> Create:
        return Create(EventLog.events, a)


class ReadEvents(Action[None, EventLog]):
    """A reader lists the 50 newest events, newest first. The detail of each shows only when the flag is on for the reader.
    The API fetches the sign-in service's keys to check the reader's token, and refuses the read when that fetch fails."""

    reads = (SHOW_EVENT_DETAIL,)
    calls = (Request(SIGN_IN, "GET", JWKS),)
    rules = (SIGN_IN_DOWN,)

    @staticmethod
    def reduce(a: None, s: EventLog, by: Actor | None) -> Show:
        shown = s.flag(SHOW_EVENT_DETAIL, by) == "on"
        newest = list(s.own(EventLog.events))[::-1][:LIMIT]
        return Show(Listing(tuple(Row(e.id, e.type, e.sent_from, e.detail if shown else None) for e in newest)))


class OrderPlaced(Arrange[EventRecord]):
    """An order placed elsewhere arrives on the company bus and the handler stores it."""

    does = "an OrderPlaced event arrives on the company bus"
    heard = OrderPlacedEvent
    carries = StoreEvent

    def detail(self, model: Any) -> dict[str, Any] | None:
        assert self.of is not None
        return {"orderId": self.of.detail.orderId}
