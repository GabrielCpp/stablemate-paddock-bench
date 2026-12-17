from ostler.book import Action, Gives, OneOf, Sends, Text
from ...infra.delivery.resource import CompanyBus
from ...viewer.state.stored_events import Event
from ...viewer.surface.queue.event_arrived import EventArrived

class SendOrder(Action):
    """Puts an OrderPlaced event on the company bus, as the orders service does."""
    order = Text(alone="the person types it", code="evctl/main.go::send")
    bus = OneOf("takes the event", "refuses the event", of=CompanyBus, code="evctl/main.go::send")
    source = "evctl/main.go::send"

    def result(order, bus):
        if bus == "refuses the event":
            return Gives("refused")
        return Gives("sent", id=Event.id), Sends(EventArrived, type="OrderPlaced", source="com.example.orders",
                                    detail={"orderId": order})
