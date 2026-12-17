from ostler.book import Answer, Endpoint, From
from ....shared.actors import reader
from ....viewer.surface.api.read_events import ReadEvents

class ForwardEvents(Endpoint):
    """Asks the viewer for the events with the reader's own token, and passes its answer on."""
    route = "GET /api/events"
    by = reader
    headers = {"Authorization": reader}
    viewer = From(ReadEvents, "unreachable", code="web/src/lib/viewer.js::readEvents")
    source = "web/src/routes/api/events/+server.js::GET"

    def result(viewer):
        if viewer == "unreachable":
            return Answer(502, "viewer unavailable")
        return viewer
