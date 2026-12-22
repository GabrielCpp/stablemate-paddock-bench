from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Answer, Endpoint, Field, From, Listed, Nothing, Opaque
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn


notice = {
    "id": Field(str), "kind": Field(str), "title": Field(str), "body": Field(str), "ticketId": Field(str),
    "assetId": Field(str), "read": Field(bool), "createdAt": Opaque(why="the service reads its own clock"),
}


class Inbox(Answer, code=200):
    items: list[dict]
    nextPageToken: str
    unreadCount: int


class ListNotifications(Endpoint):
    """Lists what happened to the tickets of a person, the newest first."""

    route = "GET /v1/notifications"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"page_size": Field(int, required=False)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::ListNotifications"

    def result(self) -> Inbox | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return Inbox(items=Listed(notice), nextPageToken=Field(str), unreadCount=Field(int))


class DeviceKnown(Answer, code=200, shape={}):
    pass


class RegisterDevice(Endpoint):
    """Tells where to push the notifications of a person."""

    route = "POST /v1/devices"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"platform": Field(str, one_of=("android", "ios")), "pushToken": Opaque(), "appVersion": Field(str)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::RegisterDevice"

    def result(self) -> tuple[DeviceKnown, Nothing] | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return DeviceKnown(), Nothing("no push reaches an emulator")


class Marked(Answer, code=200):
    marked: int


class MarkRead(Endpoint):
    """Marks notices as read, and says how many were still new."""

    route = "POST /v1/notifications:read"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"ids": Field(list, example=["NT-1"])}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::MarkRead"

    def result(self) -> tuple[Marked, Nothing] | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return Marked(marked=Field(int)), Nothing("the answer counts what changed")


class MarkAllRead(Endpoint):
    """Marks every notice of a person as read."""

    route = "POST /v1/notifications:readAll"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::MarkAllRead"

    def result(self) -> tuple[Marked, Nothing] | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return Marked(marked=Field(int)), Nothing("the answer counts what changed")
