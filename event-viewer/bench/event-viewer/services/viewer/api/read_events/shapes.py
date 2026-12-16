from __future__ import annotations

from ostler.book import Bool, Field, Id, Json, List, Object, Str

from ...model.records import EventRecord

EVENT = Object(
    "Event",
    id=Field(Id(EventRecord, of=Str()), does="the id the bus gave the event"),
    type=Field(Str(), does="the event's detail type"),
    source=Field(Str(), does="the event's source"),
    storedAt=Field(Str(format="date-time"), opaque="the handler stamps its own clock when it stores the event"),
    detail=Field(Json(), required=False, nullable=True, does="what the event carried, as its sender wrote it, present only when show-event-detail is on for the reader"),
)
EVENTS = Object(
    "Events",
    events=Field(List(EVENT), does="the 20 newest events, newest first"),
    detailUnavailable=Field(Bool(), required=False, does="set when the flag service could not be asked; no detail is shown"),
)
