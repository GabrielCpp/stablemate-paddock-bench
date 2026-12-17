from ostler.book import From, Heard, Nothing, OneOf, Refuses, Sends
from ....infra.delivery.resource import EventsDeadLetters, EventsQueue
from ....shared.actors import bus
from .action import StoreEvent

class EventArrived(Heard):
    """Stores an event the bus delivers, whatever its type, and puts aside one it could not store."""
    message = "{type}"
    by = bus
    comes_from = EventsQueue
    failed = EventsDeadLetters
    within = "10 seconds"
    stored = From(StoreEvent)
    queue = OneOf("answers", "cannot be read", "cannot remove the message", of=EventsQueue,
                  code="viewer/handle.go::handle")
    source = "viewer/handle.go::handle"

    def result(stored, queue):
        if queue == "cannot be read":
            return Nothing("it asks again after one second")
        if queue == "cannot remove the message" or isinstance(stored, Refuses):
            return stored, Sends(EventsDeadLetters)
        return stored
