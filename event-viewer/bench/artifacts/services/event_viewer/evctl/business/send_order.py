from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, Field, From, Gives, Sends
from services.event_viewer.infra.delivery.resource import CompanyBus
from services.event_viewer.viewer.event_arrived import EventArrived
from services.event_viewer.viewer.model.stored_events import Event


class Sent(Gives):
    id: str


class BusRefused(Gives):
    pass


class SendOrder(Action):
    """Puts an OrderPlaced event on the company bus, as the orders service does."""

    type Outcome = Sent | BusRefused
    order: str = Field(str, required=False, least=1, code="evctl/main.go::send")
    bus: Literal["answered", "refuses the event"] = From(
        CompanyBus, "refuses the event", code="evctl/main.go::send")
    source = "evctl/main.go::send"

    def result(self) -> BusRefused | tuple[Sent, Sends]:
        if self.bus == "refuses the event":
            return BusRefused()
        return Sent(id=Event.id), Sends(
            EventArrived, type="OrderPlaced", source="com.example.orders", detail={"orderId": self.order})
