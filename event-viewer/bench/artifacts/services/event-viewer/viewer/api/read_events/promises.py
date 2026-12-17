from ostler.book import Promise, restart
from ....shared.actors import reader
from ...queue.store_event.fixtures import listed_event
from .operation import ReadEvents

class EventsLast(Promise):
    """An event is still listed after the API restarts."""
    kind = "lasting"
    source = "viewer/store.go::Put"
    def steps(self):
        event = yield listed_event()
        yield restart("api")
        read = yield ReadEvents.by(reader)
        assert event in read.events
