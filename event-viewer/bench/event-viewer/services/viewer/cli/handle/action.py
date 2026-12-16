"""What `viewer handle` does: it takes the bus's events off its queue and stores them, and it refuses to start without its
settings."""

from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Arrange, Create, Rule, Transaction
from ostler.book.status import Exited

from ...model.events import OrderPlacedEvent
from ...model.records import EventRecord
from ...model.state import EventLog
from ..settings import NO_TABLE

NO_QUEUE = Rule[Any, Any]("Error: EVENTS_QUEUE_URL is required", lambda a, s, by: False, Exited(1))


class StartHandler(Action[None, EventLog]):
    """Whoever runs the viewer starts the queue handler. It stops at the first setting it misses."""

    rules = (NO_TABLE, NO_QUEUE)

    @staticmethod
    def reduce(a: None, s: EventLog, by: Actor | None) -> Transaction:
        return Transaction(says=())


class StoreEvent(Action[EventRecord, EventLog]):
    """The handler stores an event it took off its queue, once per id."""

    accept = EventRecord

    @staticmethod
    def reduce(a: EventRecord, s: EventLog, by: Actor | None) -> Create:
        return Create(EventLog.events, a)


class OrderPlaced(Arrange[EventRecord]):
    """An order placed elsewhere arrives on the company bus and the handler stores it."""

    does = "an OrderPlaced event arrives on the company bus"
    heard = OrderPlacedEvent
    carries = StoreEvent

    def detail(self, model: Any) -> dict[str, Any] | None:
        assert self.of is not None
        return {"orderId": self.of.detail.orderId}
