from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Answer, Command, From, Impossible, Listed, OneOf, Setting
from services.event_viewer.evctl.business.read_newest import (
    AllEvents,
    FilteredEvents,
    NotAList,
    ReadNewest,
    SignInDown,
    StoreDown,
    TokenRefused,
    ViewerSilent,
)
from services.event_viewer.shared.actors import reader
from services.event_viewer.viewer.read_events import ReadEvents, newest


class ListUsage(Answer, code=2, shape="usage: evctl list [--type TYPE]"):
    pass


class NoAddress(Answer, code=2, shape="EVCTL_API_URL is not set: give it the events API address"):
    pass


class BadAddress(Answer, code=1, shape="<why it is no address>"):
    pass


class NoReply(Answer, code=1, shape="the events API did not answer: <why>"):
    pass


class NotEvents(Answer, code=1, shape="the events API answered something that is not a list of events: <why>"):
    pass


class RefusedToken(Answer, code=1, shape="the events API answered 401: unauthorized"):
    pass


class RefusedStore(Answer, code=1, shape="the events API answered 502: store unavailable"):
    pass


class RefusedSignIn(Answer, code=1, shape="the events API answered 503: sign-in unavailable"):
    pass


class NoLines(Answer, code=0, shape="no line"):
    pass


class EventLines(Answer, code=0, shape="a line per event: <id> <type> <source>"):
    events: str | Listed


class EvctlList(Command):
    """Prints the newest events, one line each, and only those of one type when it is given."""

    type Outcome = (
        ListUsage | NoAddress | BadAddress | NoReply | NotEvents | RefusedToken | RefusedStore | RefusedSignIn
        | NoLines | EventLines | Impossible)
    typed = "evctl list"
    takes = {"--type": ReadNewest.type, "EVCTL_TOKEN": reader}
    options: Literal["understood", "not understood"] = OneOf(
        "understood", "not understood", alone="the person types them", code="evctl/main.go::list")
    address: Literal["an address", "not an address", "empty", "missing"] = Setting(
        "EVCTL_API_URL", OneOf("an address", "not an address"), of=ReadEvents, code="evctl/main.go::list")
    read: ReadNewest.Outcome = From(ReadNewest)
    source = "evctl/main.go::list"

    def result(self) -> EvctlList.Outcome:
        if self.options == "not understood":
            return ListUsage()
        if self.address == "missing" or self.address == "empty":
            return NoAddress()
        if self.address == "not an address":
            return BadAddress()
        match self.read:
            case ViewerSilent():
                return NoReply()
            case NotAList():
                return NotEvents()
            case TokenRefused():
                return RefusedToken()
            case StoreDown():
                return RefusedStore()
            case SignInDown():
                return RefusedSignIn()
            case AllEvents():
                if self.read.empty:
                    return NoLines()
                return EventLines(events=newest)
            case FilteredEvents():
                if self.read.events == "none":
                    return NoLines()
                return EventLines(events=self.read.events)
            case Impossible():
                return self.read
            case _:
                assert_never(self.read)
