from __future__ import annotations

from typing import Literal

from ostler.servicebook import Answer, Endpoint, From, Unreachable
from services.event_viewer.shared.actors import reader
from services.event_viewer.viewer.read_events import (
    EventsDetailUnknown,
    EventsListed,
    EventsWithDetail,
    NoEvents,
    NoEventsDetailUnknown,
    ReadEvents,
    SignInUnavailable,
    StoreUnavailable,
    Unauthorized,
    newest,
)

Viewer = Literal[
    "no events", "no events, details unknown", "events with detail", "events", "events, details unknown",
    "unauthorized", "store unavailable", "sign-in unavailable", "unreachable"]


class ViewerUnavailable(Answer, code=502, shape="viewer unavailable"):
    pass


class ForwardEvents(Endpoint):
    """Asks the viewer for the events with the reader's own token, and passes its answer on."""

    type Outcome = (
        NoEvents | NoEventsDetailUnknown | EventsWithDetail | EventsListed | EventsDetailUnknown
        | Unauthorized | StoreUnavailable | SignInUnavailable | ViewerUnavailable)
    route = "GET /api/events"
    by = reader
    headers = {"Authorization": reader}
    viewer: Viewer = From(
        ReadEvents, Unreachable,
        collapse={
            "no events": (NoEvents,),
            "no events, details unknown": (NoEventsDetailUnknown,),
            "events with detail": (EventsWithDetail,),
            "events": (EventsListed,),
            "events, details unknown": (EventsDetailUnknown,),
            "unauthorized": (Unauthorized,),
            "store unavailable": (StoreUnavailable,),
            "sign-in unavailable": (SignInUnavailable,),
            "unreachable": (Unreachable,),
        },
        code="web/src/lib/viewer.js::readEvents")
    source = "web/src/routes/api/events/+server.js::GET"

    def result(self) -> ForwardEvents.Outcome:
        match self.viewer:
            case "unreachable":
                return ViewerUnavailable()
            case "unauthorized":
                return Unauthorized()
            case "store unavailable":
                return StoreUnavailable()
            case "sign-in unavailable":
                return SignInUnavailable()
            case "no events":
                return NoEvents(events=[], detail=False, detailUnavailable=False)
            case "no events, details unknown":
                return NoEventsDetailUnknown(events=[], detail=False, detailUnavailable=True)
            case "events with detail":
                return EventsWithDetail(events=newest, detail=True, detailUnavailable=False)
            case "events":
                return EventsListed(events=newest, detail=False, detailUnavailable=False)
            case "events, details unknown":
                return EventsDetailUnknown(events=newest, detail=False, detailUnavailable=True)
