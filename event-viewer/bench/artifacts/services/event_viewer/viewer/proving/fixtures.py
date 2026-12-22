from ostler.servicebook import fixture, until
from services.event_viewer.shared.actors import bus, reader
from services.event_viewer.evctl.proving.fixtures import placed_order
from services.event_viewer.viewer.read_events import ReadEvents
from services.event_viewer.viewer.model.stored_events import Event
from services.event_viewer.viewer.event_arrived import EventArrived

@fixture(Event)
def new_event(type="OrderPlaced", source="com.example.orders", detail={"orderId": "o-1"}):
    """An event of any type, delivered by the bus. The list may not show it yet."""
    return (yield EventArrived.by(bus, type=type, source=source, detail=detail))

@fixture(Event)
def listed_event(order="o-1"):
    """An order event sent with evctl, which the list already shows."""
    event = yield placed_order(order=order)
    yield until(ReadEvents.by(reader), lambda answer: event in answer.events, within="10 seconds")
    return event
