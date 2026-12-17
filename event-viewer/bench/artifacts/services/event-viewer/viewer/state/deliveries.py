from ostler.book import State
from ...infra.delivery.resource import EventsDeadLetters, EventsQueue

class Deliveries(State):
    """Each message that carries an event to the viewer."""
    where = (EventsQueue, EventsDeadLetters)
    permitted = ("waiting", "removed", "put aside")
