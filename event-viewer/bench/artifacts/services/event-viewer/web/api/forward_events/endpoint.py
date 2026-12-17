from ostler.book import Answer, Endpoint, From
from ....shared.actors import reader
from ....viewer.api.read_events.endpoint import ReadEvents

class ForwardEvents(Endpoint):
    """Asks the viewer for the events with the reader's own token, and passes its answer on."""
    route = "GET /api/events"
    by = reader
    viewer = From(ReadEvents, "unreachable", code="web/src/lib/viewer.js::readEvents")
    source = "web/src/routes/api/events/+server.js::GET"

    def result(viewer):
        if viewer == "unreachable":
            return Answer(502, "viewer unavailable")
        return viewer
