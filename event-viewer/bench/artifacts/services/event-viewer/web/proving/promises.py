from ostler.book import Promise, until
from ...shared.actors import reader
from ...viewer.proving.fixtures import new_event
from ..surface.ui.event_list import EventList

class NewEventsShowByThemselves(Promise):
    """An event that happens while the page is open shows without a reload."""
    kind = "arriving"
    source = "web/src/routes/+page.svelte"
    def steps(self):
        yield EventList.by(reader)
        event = yield new_event()
        yield until(EventList.by(reader), lambda answer: event in answer.events, within="15 seconds")
