from ostler.book import Call, Part, Screen, Unreachable
from ....shared.actors import reader
from ....shared.vendors import auth0, launchdarkly, pages_report, show_detail
from ...api.forward_events.operation import ForwardEvents
from ...model.dependencies import viewer

def some(answer) -> bool:
    return bool(answer.events)

class EventList(Screen):
    """The newest events, one row each, read again every five seconds."""
    path = "/"
    by = reader
    others_see = auth0.SignInPage
    reads = (ForwardEvents, Call(launchdarkly, "ReadFlagsInBrowser"), *pages_report)
    title = Part("heading", "Events")
    table = Part("table", "Events", when=some)
    type = Part("columnheader", "Type", when=some)
    origin = Part("columnheader", "Source", when=some)
    stored = Part("columnheader", "Stored", when=some)
    detail = Part("columnheader", "Detail", when=show_detail)
    rows = Part("row", lists="events")
    empty = Part("paragraph", "No events yet.", when=lambda answer: not answer.events)
    server_down = Part("alert", "Can't reach the server. Retrying every 5 seconds.",
                       when=Unreachable(viewer))
    flags_down = Part("status", "Details unavailable: the flag service can't be reached.",
                      when=Unreachable(launchdarkly))
    source = "web/src/routes/+page.svelte"
