from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, From, Gives, Writes
from services.event_viewer.infra.delivery.resource import EventsQueue
from services.event_viewer.viewer.business.store_event import CannotBeKept, KeptBefore, KeptNow, Refused, StoreEvent
from services.event_viewer.viewer.model.deliveries import Deliveries


class NothingTaken(Gives):
    pass


class KeptNotRemoved(Gives):
    pass


class SettleDelivery(Action):
    """Takes a message off the queue once its event is kept. One failed try puts it aside."""

    type Outcome = NothingTaken | KeptNotRemoved | StoreEvent.Outcome
    queue: Literal["answered", "cannot be read", "cannot remove the message"] = From(
        EventsQueue, "cannot be read", "cannot remove the message", code="viewer/handle.go::handle")
    event: StoreEvent.Outcome = From(StoreEvent)
    source = "viewer/handle.go::handle"

    def result(self) -> NothingTaken | tuple[KeptNotRemoved | StoreEvent.Outcome, Writes]:
        if self.queue == "cannot be read":
            return NothingTaken()
        match self.event:
            case Refused() | CannotBeKept():
                return self.event, Writes(Deliveries, "put aside")
            case KeptBefore() | KeptNow():
                if self.queue == "cannot remove the message":
                    return KeptNotRemoved(), Writes(Deliveries, "put aside")
                return self.event, Writes(Deliveries, "removed")
            case _:
                assert_never(self.event)
