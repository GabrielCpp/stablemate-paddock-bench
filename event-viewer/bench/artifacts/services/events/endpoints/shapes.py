"""The bodies the events API answers, each declared once."""

from ostler.book import Bool, Field, Id, List, Object, Str

from ..model.records import EventRecord, Order

DETAIL = Object("Detail", orderId=Field(Id(Order, of=Str(), strangers="the orders service chooses it, and the viewer shows it as the event carried it"),
                                         does="the order the event is about"))

EVENT = Object(
    "Event",
    id=Field(Id(EventRecord, of=Str()), does="the id the bus gave the event"),
    type=Field(Str(), does="the event's detail type"),
    source=Field(Str(), does="the event's source"),
    storedAt=Field(Str(format="date-time"), opaque="the handler stamps its own clock when it stores the event"),
    detail=Field(DETAIL, required=False, nullable=True, does="present only when show-event-detail is on for the reader"),
)

EVENTS = Object(
    "Events",
    events=Field(List(EVENT), does="the 50 newest events, newest first"),
    detailUnavailable=Field(Bool(), required=False, does="set when the flag service could not be asked; no detail is shown"),
)
