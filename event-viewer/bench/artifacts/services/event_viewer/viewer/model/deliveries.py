from enum import StrEnum

from ostler.servicebook import State
from services.event_viewer.infra.delivery.resource import EventsDeadLetters, EventsQueue


class Deliveries(State):
    """Each message that carries an event to the viewer."""

    where = (EventsQueue, EventsDeadLetters)

    class Value(StrEnum):
        WAITING = "waiting"
        REMOVED = "removed"
        PUT_ASIDE = "put aside"
