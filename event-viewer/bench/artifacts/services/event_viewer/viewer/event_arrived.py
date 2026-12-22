from __future__ import annotations

from typing import assert_never

from ostler.servicebook import From, Heard, Logs, Nothing
from services.event_viewer.infra.delivery.resource import EventsDeadLetters, EventsQueue
from services.event_viewer.infra.storage.resource import EventsTable
from services.event_viewer.shared.actors import bus
from services.event_viewer.viewer.business.settle_delivery import KeptNotRemoved, NothingTaken, SettleDelivery
from services.event_viewer.viewer.business.store_event import CannotBeKept, KeptBefore, KeptNow, Refused, StoreEvent


class EventArrived(Heard):
    """Takes every event the bus delivers, whatever its type."""

    message = "{type}"
    by = bus
    comes_from = EventsQueue
    failed = EventsDeadLetters
    within = "10 seconds"
    takes = {"body": StoreEvent.message}
    settled: SettleDelivery.Outcome = From(SettleDelivery)
    needs = ((EventsTable, "put"), (EventsQueue, "receive", "delete"))
    source = "viewer/handle.go::handle"

    def result(self) -> Logs | tuple[Logs, Nothing]:
        match self.settled:
            case NothingTaken():
                return Logs("receive: <why>"), Nothing("it asks again after one second")
            case Refused():
                return Logs(f"rejected message, left for the dead-letter queue: {self.settled.why}")
            case CannotBeKept():
                return Logs("store event <id>: <why>")
            case KeptNotRemoved():
                return Logs("delete: <why>")
            case KeptBefore():
                return Logs("event <id> already stored")
            case KeptNow():
                return Logs("stored event <id>")
            case _:
                assert_never(self.settled)
