from ostler.book import Journey, until
from ....shared.actors import reader
from ...queue.store_event.fixtures import listed_event, new_event
from .operation import ReadEvents

class SeeANewEvent(Journey):
    """A reader sees an event soon after it happens, above the one before it."""
    def steps(self):
        first = yield listed_event()
        second = yield new_event(type="UserRegistered")
        read = yield until(ReadEvents.by(reader), lambda answer: second in answer.events,
                           within="10 seconds")
        assert read.events.index(second) < read.events.index(first)
