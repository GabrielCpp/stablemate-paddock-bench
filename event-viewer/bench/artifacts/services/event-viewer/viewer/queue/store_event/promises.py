from ostler.book import Promise
from ....shared.actors import bus, reader
from ...api.read_events.operation import ReadEvents
from .fixtures import listed_event, new_event
from .operation import EventArrived

class KeptOnce(Promise):
    """An event the queue delivers twice is listed once."""
    kind = "repeated"
    source = "viewer/store.go::Put"
    def steps(self):
        event = yield new_event()
        yield EventArrived.by(bus, id=event.id)
        yield listed_event()
        read = yield ReadEvents.by(reader)
        assert [each.id for each in read.events].count(event.id) == 1
