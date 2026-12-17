from ostler.book import From, Heard, Logs, Nothing
from ....infra.delivery.resource import EventsDeadLetters, EventsQueue
from ....shared.actors import bus
from ...business.settle_delivery import SettleDelivery
from ...business.store_event import StoreEvent

class EventArrived(Heard):
    """Takes every event the bus delivers, whatever its type."""
    message = "{type}"
    by = bus
    comes_from = EventsQueue
    failed = EventsDeadLetters
    within = "10 seconds"
    takes = {"body": StoreEvent.message}
    settled = From(SettleDelivery)
    source = "viewer/handle.go::handle"

    def result(settled):
        if settled == "nothing taken":
            return Logs("receive: <why>"), Nothing("it asks again after one second")
        if settled == "refused":
            return Logs(f"rejected message, left for the dead-letter queue: {settled.why}")
        if settled == "cannot be kept":
            return Logs("store event <id>: <why>")
        if settled == "kept, not removed":
            return Logs("delete: <why>")
        if settled == "kept before":
            return Logs("event <id> already stored")
        return Logs("stored event <id>")
