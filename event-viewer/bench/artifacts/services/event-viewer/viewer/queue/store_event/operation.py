from ostler.book import Heard
from ....shared.actors import bus
from ...model.dependencies import infra
from .action import StoreEvent

class EventArrived(Heard):
    """Keeps an event the bus delivers, whatever its type."""
    message = "{type}"
    by = bus
    does = StoreEvent
    within = "10 seconds"
    failed = infra.EventsDeadLetters
    source = "viewer/handle.go::handle"
