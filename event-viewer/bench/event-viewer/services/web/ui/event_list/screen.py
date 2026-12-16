from __future__ import annotations

from ostler.book import Interaction
from ostler.book.phases import Condition, Phase
from ostler.book.screen import Banner, Screen, Text
from ostler.book.wanted import request

from ...model.dependencies import SHOW_EVENT_DETAIL
from .action import LookAtTheEvents, Looked

DETAIL_COLUMN = Text("detail-column", "Detail", does="the column of what each event carried, shown when the flag is on")


class EventList(Screen):
    source = ("web/src/routes/+page.svelte", "web/src/lib/list.js")
    route = "/"
    name = "Events"
    first = True
    host = "web"
    root = Text("event-list", does="the list a signed-in reader sees")
    reads = (SHOW_EVENT_DETAIL,)
    api = "/api"
    sends = (request("GET", "/api/events"),)
    detail_column = DETAIL_COLUMN
    server_down = Banner("server-down", "Can't reach the server. Retrying every 5 seconds.",
                         does="says the last call failed and keeps the list it had")
    flags_down = Text("flags-down", does="says the flag service can't be reached, by the browser or by the API. The Detail column stays hidden when it is the browser")
    no_events = Text("no-events", does="reads No events yet., in place of the table, when no event is stored")
    event_type = Text("event-type", does="the type of each event", per_row=True)
    event_source = Text("event-source", does="where each event came from", per_row=True)
    event_stored = Text("event-stored", does="when each event was stored", per_row=True)
    event_detail = Text("event-detail", does="what each event carried, or an ellipsis when it carried nothing", per_row=True)
    phases = (
        Phase("detail on", shows=(DETAIL_COLUMN,), because="the flag is on for the reader, so the page shows the detail",
              when=Condition("the flag is on for the reader", holds=lambda model, by: model.flag(SHOW_EVENT_DETAIL, by) == "on")),
        Phase("detail off", hides=(DETAIL_COLUMN,), because="the flag is off for the reader, so the page hides the detail",
              when=Condition("the flag is off for the reader", holds=lambda model, by: model.flag(SHOW_EVENT_DETAIL, by) == "off")),
    )


class OpenEventList(Interaction[Looked]):
    screen = EventList
    does = "the reader signs in, opens the event list and reads the row of an event"
    carries = LookAtTheEvents
    source = ("web/src/routes/+page.svelte", "web/src/lib/list.js")
