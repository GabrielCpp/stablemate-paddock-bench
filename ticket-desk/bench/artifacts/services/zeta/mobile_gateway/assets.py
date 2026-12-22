from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Answer, Endpoint, Field, From, Listed, Opaque
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.home import card
from services.zeta.mobile_gateway.tickets import TitleMissing
from services.zeta.ticket.model.tickets import Ticket
from services.zeta.ticket.tickets import NoTitle, Opened, OpenTicket

device = {
    "id": Field(str), "tag": Field(str), "kind": Field(str), "model": Field(str), "status": Field(str),
    "location": Field(str), "warrantyEnd": Opaque(object, why="a device may have no warranty"),
}


class MyDevices(Answer, code=200):
    assets: list[dict]


class ListMyAssets(Endpoint):
    """Lists the devices the company lent a person."""

    route = "GET /v1/assets"
    by = customer
    headers = {"Authorization": customer}
    source = "mobile-gateway/service/more.go::ListMyAssets"

    def result(self) -> MyDevices:
        return MyDevices(assets=Listed(device))


class ProblemReported(Answer, code=200, shape=card):
    pass


class ReportProblem(Endpoint):
    """Opens a ticket on a device of the person."""

    route = "POST /v1/assets/{id}:reportProblem"
    by = customer
    headers = {"Authorization": customer}
    takes = {"id": Field(str), "title": Ticket.title, "description": Ticket.description}
    opened: OpenTicket.Outcome = From(OpenTicket, code="mobile-gateway/service/more.go::ReportAssetProblem")
    source = "mobile-gateway/service/more.go::ReportAssetProblem"

    def result(self) -> ProblemReported | TitleMissing:
        match self.opened:
            case NoTitle():
                return TitleMissing()
            case Opened():
                return ProblemReported()
            case _:
                assert_never(self.opened)
