from ostler.servicebook import Promise, restart
from services.event_viewer.shared.actors import bus, reader
from services.event_viewer.viewer.read_events import EventsListed, ReadEvents
from services.event_viewer.viewer.event_arrived import EventArrived
from services.event_viewer.viewer.proving.fixtures import listed_event, new_event

class EventsLast(Promise):
    """An event is still listed after the API restarts."""
    kind = "lasting"
    source = "viewer/store.go::Put"
    def steps(self):
        event = yield listed_event()
        yield restart("api")
        read = yield ReadEvents.by(reader, expect=EventsListed)
        assert event in read.events

class KeptOnce(Promise):
    """An event the queue delivers twice is listed once."""
    kind = "repeated"
    source = "viewer/store.go::Put"
    def steps(self):
        event = yield new_event()
        yield EventArrived.by(bus, id=event.id)
        yield listed_event()
        read = yield ReadEvents.by(reader, expect=EventsListed)
        assert [each.id for each in read.events].count(event.id) == 1
