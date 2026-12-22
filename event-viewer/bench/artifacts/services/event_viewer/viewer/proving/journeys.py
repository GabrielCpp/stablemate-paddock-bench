from ostler.servicebook import Journey, until
from services.event_viewer.shared.actors import reader, visitor
from services.event_viewer.viewer.proving.fixtures import listed_event, new_event
from services.event_viewer.viewer.read_events import ReadEvents, Unauthorized

class SeeANewEvent(Journey):
    """A reader sees an event soon after it happens, above the one before it."""
    def steps(self):
        first = yield listed_event()
        second = yield new_event(type="UserRegistered")
        read = yield until(ReadEvents.by(reader), lambda answer: second in answer.events,
                           within="10 seconds")
        assert read.events.index(second) < read.events.index(first)

class KeepEventsPrivate(Journey):
    """Somebody who signed in nowhere, or only to another program, asks for the events and gets none."""
    def steps(self):
        yield listed_event()
        yield ReadEvents.by(None, expect=Unauthorized)
        yield ReadEvents.by(visitor, expect=Unauthorized)
