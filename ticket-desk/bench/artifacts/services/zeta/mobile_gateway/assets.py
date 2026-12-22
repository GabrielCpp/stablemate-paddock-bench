from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Carries, Condition, Endpoint, Field, From, Listed, Opaque
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotFound
from services.zeta.mobile_gateway.home import card
from services.zeta.mobile_gateway.finding import FindDevice, Gone, There
from services.zeta.mobile_gateway.model.shelf import Device
from services.zeta.mobile_gateway.tickets import TitleMissing
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.zeta.ticket.model.tickets import Ticket
from services.zeta.ticket.tickets import KeepTicket, NoTitle, Opened

device = {
    "id": Device.id, "tag": Device.tag, "kind": Field(str), "model": Field(str), "status": Field(str),
    "location": Field(str), "warrantyEnd": Opaque(object, why="a device may have no warranty"),
}


class MyDevices(Answer, code=200):
    assets: list[dict]


class ListMyAssets(Endpoint):
    """Lists the devices the company lent a person."""

    route = "GET /v1/assets"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::ListMyAssets"

    def result(self) -> MyDevices | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return MyDevices(assets=Listed(device))


class DeviceShown(Answer, code=200, shape=device):
    pass


class ReadDevice(Endpoint):
    """Gives one device the company lent a person."""

    route = "GET /v1/assets/{asset_id}"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"asset_id": Device.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    device: FindDevice.Outcome = From(FindDevice)
    source = "mobile-gateway/service/more.go::GetAsset"

    def result(self) -> DeviceShown | NotFound | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.device:
            case Gone():
                return NotFound()
            case There():
                return DeviceShown()
            case _:
                assert_never(self.device)


class ProblemReported(Answer, code=200, shape=card):
    pass


class OpenDeviceTicket(Action):
    """Opens a ticket on a device, and names it after the device when the person gives it no title."""

    type Outcome = Opened | NoTitle
    title: Literal["said or left out", "blank"] = Condition(
        {"said or left out": Ticket.title, "blank": Carries(title="   ")}, code="ticket/service/service.go::Create")
    kept: KeepTicket.Outcome = From(KeepTicket)
    source = "mobile-gateway/service/more.go::ReportAssetProblem"

    def result(self) -> OpenDeviceTicket.Outcome:
        if self.title == "blank":
            return NoTitle()
        return self.kept


class ReportProblem(Endpoint):
    """Opens a ticket on a device of the person."""

    route = "POST /v1/assets/{asset_id}:reportProblem"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"asset_id": Device.id, "title": Field(str, required=False), "description": Ticket.description}
    caller: CheckCaller.Outcome = From(CheckCaller)
    device: FindDevice.Outcome = From(FindDevice)
    opened: OpenDeviceTicket.Outcome = From(OpenDeviceTicket)
    source = "mobile-gateway/service/more.go::ReportAssetProblem"

    def result(self) -> ProblemReported | TitleMissing | NotFound | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        if isinstance(self.device, Gone):
            return NotFound()
        match self.opened:
            case NoTitle():
                return TitleMissing()
            case Opened():
                return ProblemReported()
            case _:
                assert_never(self.opened)
