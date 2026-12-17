from ostler.book import Call, From, GoesTo, OneOf, Part, Screen, Shows
from services.third_party.auth0.ui.sign_in.screen import SignInPage
from ....shared.actors import reader
from ....shared.vendors import launchdarkly, pages_report, show_detail
from ...api.forward_events.endpoint import ForwardEvents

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

    session = OneOf("signed in", "not signed in", "back from sign-in with a code that fails",
                    of=SignInPage, code="web/src/routes/+page.svelte::signIn")
    token = OneOf("renewed", "ended", "cannot be renewed", of=SignInPage,
                  code="web/src/routes/+page.svelte::refresh")
    answer = From(ForwardEvents, "unreachable", code="web/src/routes/+page.svelte::refresh")
    before = OneOf("nothing read yet", "rows", "rows with details unavailable", "an empty list",
                   "an empty list with details unavailable",
                   alone="what this page read five seconds ago", code="web/src/lib/list.js::failed")
    column = OneOf("on", "off", "unreachable", of=show_detail,
                   code="web/src/routes/+page.svelte::watchFlag")
    source = ("web/src/routes/+page.svelte", "web/src/lib/list.js::answered",
              "web/src/lib/list.js::detailText")

    def result(session, token, answer, before, column):
        if session == "not signed in":
            return GoesTo(SignInPage)
        if session == "back from sign-in with a code that fails":
            return Shows("a blank page")
        if token == "ended":
            return GoesTo(SignInPage)
        details = [EventList.detail] if column == "on" else []
        if token == "cannot be renewed" or answer == "unreachable" or answer.code != 200:
            kept_notice = (before == "rows with details unavailable"
                           or before == "an empty list with details unavailable")
            said = [EventList.details_down] if kept_notice else []
            if before == "an empty list" or before == "an empty list with details unavailable":
                return Shows(EventList.title, EventList.server_down, *said, EventList.empty)
            rows = "none" if before == "nothing read yet" else "those read before"
            return Shows(EventList.title, EventList.server_down, *said, EventList.table, *details,
                         rows=rows)
        said = [EventList.details_down] if answer.detailUnavailable else []
        if answer.events == "none":
            return Shows(EventList.title, *said, EventList.empty)
        if column != "on":
            return Shows(EventList.title, *said, EventList.table, rows=answer.events)
        return Shows(EventList.title, *said, EventList.table, EventList.detail, rows=answer.events,
                     in_detail="the detail" if answer.detail else "…")
