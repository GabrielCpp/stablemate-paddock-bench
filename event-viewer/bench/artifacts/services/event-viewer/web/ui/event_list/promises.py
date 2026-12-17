from ostler.book import Promise, until
from ....shared.actors import reader
from ...model.dependencies import viewer
from .screen import EventList

class NewEventsShowByThemselves(Promise):
    """An event that happens while the page is open shows without a reload."""
    kind = "arriving"
    source = "web/src/routes/+page.svelte"
    def steps(self):
        yield EventList.by(reader)
        event = yield viewer.new_event()
        yield until(EventList.by(reader), lambda answer: event in answer.events, within="15 seconds")
