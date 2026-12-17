from ostler.book import fixture, until
from ....shared.actors import bus, reader
from ...api.read_events.operation import ReadEvents
from ...model.dependencies import evctl
from ...model.records import Event
from .operation import EventArrived

@fixture(Event)
def new_event(type="OrderPlaced", source="com.example.orders", detail={"orderId": "o-1"}):
    """An event of any type, delivered by the bus. The list may not show it yet."""
    return (yield EventArrived.by(bus, type=type, source=source, detail=detail))

@fixture(Event)
def listed_event(order="o-1"):
    """An order event sent with evctl, which the list already shows."""
    event = yield evctl.placed_order(order=order)
    yield until(ReadEvents.by(reader), lambda answer: event in answer.events, within="10 seconds")
    return event
