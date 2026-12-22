from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Answer, Command, From, Grant, OneOf, Setting
from services.event_viewer.evctl.business.send_order import BusRefused, Sent, SendOrder
from services.event_viewer.infra.delivery.resource import CompanyBus


class SendUsage(Answer, code=2, shape="usage: evctl send --order ID"):
    pass


class BusSaidNo(Answer, code=1, shape="the bus refused the event: <why>"):
    pass


class SentOnNamedBus(Answer, code=0, shape="sent OrderPlaced on <EVCTL_BUS>: <id>"):
    id: str


class SentOnCompanyBus(Answer, code=0, shape="sent OrderPlaced on company-bus: <id>"):
    id: str


class EvctlSend(Command):
    """Sends one order event from a terminal."""

    type Outcome = SendUsage | BusSaidNo | SentOnNamedBus | SentOnCompanyBus
    typed = "evctl send"
    takes = {"--order": SendOrder.order}
    options: Literal["understood", "not understood", "no --order"] = OneOf(
        "understood", "not understood", "no --order", alone="the person types them", code="evctl/main.go::send")
    bus_name: Literal["given", "empty", "missing"] = Setting(
        "EVCTL_BUS", default="company-bus", code=("evctl/main.go::send", "evctl/main.go::defaultBus"))
    sent: SendOrder.Outcome = From(SendOrder)
    needs = (Grant(CompanyBus, "put events"),)
    source = "evctl/main.go::send"

    def result(self) -> EvctlSend.Outcome:
        if self.options != "understood":
            return SendUsage()
        match self.sent:
            case BusRefused():
                return BusSaidNo()
            case Sent():
                if self.bus_name == "given":
                    return SentOnNamedBus(id=self.sent.id)
                return SentOnCompanyBus(id=self.sent.id)
            case _:
                assert_never(self.sent)
