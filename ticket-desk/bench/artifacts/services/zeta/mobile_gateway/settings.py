from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Answer, Carries, Condition, Endpoint, Field, From, Listed, Nothing
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn

channel = {"kind": Field(str), "push": Field(bool), "sms": Field(bool), "inApp": Field(bool)}


class SettingsShown(Answer, code=200):
    channels: list[dict]
    locale: str
    timeZone: str


class ReadSettings(Endpoint):
    """Gives how a person wants to be told, with their language and their time zone."""

    route = "GET /v1/preferences"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::GetPreferences"

    def result(self) -> SettingsShown | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return SettingsShown(channels=Listed(channel), locale=Field(str), timeZone=Field(str))


class UnknownKind(Answer, code=400, shape={"code": 3, "message": "unknown notification kind", "details": []}):
    pass


class KeepSettings(Endpoint):
    """Keeps how a person wants to be told, and leaves what they did not send."""

    route = "PUT /v1/preferences"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"settings": Field(dict)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    sent: Literal["new comments", "a kind nobody sends"] = Condition(
        {"new comments": Carries(settings={
            "channels": [{"kind": "ticket.comment", "push": True, "sms": False, "inApp": True}]}),
         "a kind nobody sends": Carries(settings={
             "channels": [{"kind": "ticket.sneezed", "push": True, "sms": False, "inApp": True}]})},
        code="user/service/service.go::SetPreferences")
    source = "mobile-gateway/service/more.go::SetPreferences"

    def result(self) -> tuple[SettingsShown, Nothing] | UnknownKind | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.sent:
            case "a kind nobody sends":
                return UnknownKind()
            case "new comments":
                return (SettingsShown(channels=Listed(channel), locale=Field(str), timeZone=Field(str)),
                        Nothing("the answer carries what is kept"))
            case _:
                assert_never(self.sent)
