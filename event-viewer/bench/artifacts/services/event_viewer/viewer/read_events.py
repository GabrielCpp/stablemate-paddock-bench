from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, assert_never

from ostler.servicebook import Answer, Call, Endpoint, From, Listed
from services.event_viewer.infra.storage.resource import EventsTable
from services.event_viewer.shared.actors import reader
from services.event_viewer.viewer.business.check_sign_in import CheckSignIn, NotSignedIn, SignInUnreachable
from services.event_viewer.viewer.business.list_events import Listing, ListEvents, StoreUnreachable
from services.event_viewer.viewer.model.stored_events import Event, StoredEvents
from services.third_party.launchdarkly.telemetry.operation import ReportHealth, ReportUse

newest: Listed[Event, StoredEvents, Literal[20]] = Listed(
    Event, StoredEvents, most=20, order="storedAt", newest_first=True)


class NoEvents(Answer, code=200):
    events: list[Any]
    detail: bool
    detailUnavailable: bool


class NoEventsDetailUnknown(Answer, code=200):
    events: list[Any]
    detail: bool
    detailUnavailable: bool


class EventsWithDetail(Answer, code=200):
    events: Listed[Event, StoredEvents, Literal[20]]
    detail: bool
    detailUnavailable: bool


class EventsListed(Answer, code=200):
    events: Listed[Event, StoredEvents, Literal[20]]
    detail: bool
    detailUnavailable: bool


class EventsDetailUnknown(Answer, code=200):
    events: Listed[Event, StoredEvents, Literal[20]]
    detail: bool
    detailUnavailable: bool


class Unauthorized(Answer, code=401, shape="unauthorized"):
    pass


class StoreUnavailable(Answer, code=502, shape="store unavailable"):
    pass


class SignInUnavailable(Answer, code=503, shape="sign-in unavailable"):
    pass


class ReadEvents(Endpoint):
    """Lists the 20 newest events to a signed-in reader."""

    type Outcome = (
        NoEvents | NoEventsDetailUnknown | EventsWithDetail | EventsListed | EventsDetailUnknown
        | Unauthorized | StoreUnavailable | SignInUnavailable)
    route = "GET /api/events"
    by = reader
    headers = {"Authorization": CheckSignIn.token}
    read: ListEvents.Outcome = From(ListEvents)
    calls = (Call(ReportUse), Call(ReportHealth))
    needs = ((EventsTable, "query"),)
    source = "viewer/server.go::Routes"

    def result(self) -> ReadEvents.Outcome:
        match self.read:
            case SignInUnreachable():
                return SignInUnavailable()
            case NotSignedIn():
                return Unauthorized()
            case StoreUnreachable():
                return StoreUnavailable()
            case Listing():
                if self.read.empty:
                    if self.read.detail_unavailable:
                        return NoEventsDetailUnknown(events=[], detail=False, detailUnavailable=True)
                    return NoEvents(events=[], detail=False, detailUnavailable=False)
                if self.read.detail_unavailable:
                    return EventsDetailUnknown(events=newest, detail=False, detailUnavailable=True)
                if self.read.detail:
                    return EventsWithDetail(events=newest, detail=True, detailUnavailable=False)
                return EventsListed(events=newest, detail=False, detailUnavailable=False)
            case _:
                assert_never(self.read)
