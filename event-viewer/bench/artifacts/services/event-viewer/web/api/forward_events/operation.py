from ostler.book import Answer, Call, Endpoint, Unreachable
from ....shared.actors import reader
from ...model.dependencies import viewer

class ForwardEvents(Endpoint):
    """Asks the viewer for the events with the reader's own token, and passes its answer on."""
    route = "GET /api/events"
    by = reader
    calls = (Call(viewer, "ReadEvents",
                  refused={Unreachable: Answer(502, "viewer unavailable")}),)
    source = "web/src/routes/api/events/+server.js::GET"
