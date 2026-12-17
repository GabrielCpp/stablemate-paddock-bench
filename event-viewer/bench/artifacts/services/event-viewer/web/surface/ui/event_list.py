from ostler.book import Call, From, GoesTo, Part, Screen, Shows
from services.third_party.auth0.ui.sign_in.screen import SignInPage
from ....shared.actors import reader
from ....shared.vendors import launchdarkly, pages_report
from ...business.refresh_list import RefreshList

class EventList(Screen):
    """The newest events, one row each, read again every five seconds."""
    path = "/"
    by = reader
    others_see = SignInPage
    reads = (Call(launchdarkly, "ReadFlagsInBrowser"), *pages_report)

    title = Part("heading", "Events")
    server_down = Part("alert", "Can't reach the server. Retrying every 5 seconds.")
    details_down = Part("status", "Details unavailable: the flag service can't be reached.")
    empty = Part("paragraph", "No events yet.")
    table = Part("table", "Events")
    type = Part("columnheader", "Type", inside="table")
    origin = Part("columnheader", "Source", inside="table")
    stored = Part("columnheader", "Stored", inside="table")
    detail = Part("columnheader", "Detail")

    read = From(RefreshList)
    source = "web/src/routes/+page.svelte"

    def result(read):
        if read == "must sign in":
            return GoesTo(SignInPage)
        if read == "sign-in failed":
            return Shows("a blank page")
        shown = [EventList.title]
        if read.server_down:
            shown.append(EventList.server_down)
        if read.now == "rows with details unavailable" or read.now == "an empty list with details unavailable":
            shown.append(EventList.details_down)
        if read.now == "an empty list" or read.now == "an empty list with details unavailable":
            return Shows(*shown, EventList.empty)
        if not read.column:
            return Shows(*shown, EventList.table, rows=read.rows)
        return Shows(*shown, EventList.table, EventList.detail, rows=read.rows, in_detail=read.in_detail)
