"""The page a reader keeps open: the 50 newest events, newest first, asked of the API again every 5 seconds. The Detail
column follows the reader's show-event-detail flag as the browser reads it, and changes while the page is open."""

from __future__ import annotations

from ostler.book import Interaction
from ostler.book.phases import Condition, Phase
from ostler.book.screen import Banner, Screen, Text
from ostler.book.wanted import request

from ..model.actions import ReadEvents
from ..model.dependencies import SHOW_EVENT_DETAIL

DETAIL_COLUMN = Text("detail-column", "Detail", does="the column of what each event carried, shown when the flag is on")


class EventList(Screen):
    source = ("web/src/App.svelte",)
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
    flags_down = Text("flags-down", does="says the flag service can't be reached, and the Detail column stays hidden")
    no_events = Text("no-events", does="says no event is stored yet")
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


class OpenEventList(Interaction[None]):
    screen = EventList
    does = "the reader signs in and opens the event list"
    carries = ReadEvents
    source = ("web/src/App.svelte",)
