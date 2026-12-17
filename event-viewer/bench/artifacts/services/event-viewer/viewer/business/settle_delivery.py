from ostler.book import Action, From, Gives, Writes
from ...infra.delivery.resource import EventsQueue
from ..state.deliveries import Deliveries
from .store_event import StoreEvent

class SettleDelivery(Action):
    """Takes a message off the queue once its event is kept. One failed try puts it aside."""
    queue = From(EventsQueue, "cannot be read", "cannot remove the message",
                 code="viewer/handle.go::handle")
    event = From(StoreEvent)
    source = "viewer/handle.go::handle"

    def result(queue, event):
        if queue == "cannot be read":
            return Gives("nothing taken")
        if event == "refused" or event == "cannot be kept":
            return event, Writes(Deliveries, "put aside")
        if queue == "cannot remove the message":
            return Gives("kept, not removed"), Writes(Deliveries, "put aside")
        return event, Writes(Deliveries, "removed")
