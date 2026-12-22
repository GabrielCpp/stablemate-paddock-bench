from enum import StrEnum
from typing import Any

from ostler.servicebook import (
    Action,
    Actor,
    Answer,
    Endpoint,
    Field,
    From,
    Gives,
    Opaque,
    Record,
    State,
    Unseen,
    Writes,
    fixture,
    secret,
)

keeper = Actor("keeper", signs_in=secret("flag-keeper"))
program = Actor("program", signs_in=secret("flag-reader"))


class Turned(Record):
    """What one flag says for one person."""

    key = Field(str)
    person = Field(str)
    value = Field(str)
    unique = (("key", "person"),)


Unseen(Turned.key, "the vendor names a flag by its key as the name of a member, which a shape cannot bind", kind="external")
Unseen(Turned.person, "the vendor takes the person in the address and never gives it back", kind="external")


class FlagsSent(Answer, code=200, stays_open=True):
    flags: dict[str, Any]


class FlagsToBrowser(Answer, code=200, shape={"{key}": {"value": Turned.value}}, stays_open=True):
    pass


class FlagsOnceToBrowser(Answer, code=200, shape={"{key}": {"value": Turned.value}}):
    pass


class ReadFlags(Endpoint):
    """Sends a program every flag, then each change as it happens."""

    route = "GET /all"
    by = program
    source = "https://launchdarkly.com/docs/sdk/concepts/client-side-server-side"

    def result(self) -> FlagsSent:
        return FlagsSent(flags=Opaque(dict, why="its form is private to the vendor's library"))


class ReadFlagsInBrowser(Endpoint):
    """Tells a browser which flags are on for the person who uses it, then each change."""

    route = "GET /eval/{client}/{person}"
    source = "https://launchdarkly.com/docs/sdk/concepts/client-side-server-side"

    def result(self) -> FlagsToBrowser:
        return FlagsToBrowser()


class ReadFlagsOnceInBrowser(Endpoint):
    """Tells a browser the same when it cannot hold a connection open."""

    route = "GET /sdk/evalx/{client}/contexts/{person}"
    source = "https://launchdarkly.com/docs/sdk/concepts/client-side-server-side"

    def result(self) -> FlagsOnceToBrowser:
        return FlagsOnceToBrowser()


class Flags(State[Turned, Any]):
    """Every flag the vendor keeps turned, for each person."""

    where = ReadFlagsInBrowser

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"


class TurnedNow(Gives):
    pass


class Turn(Action):
    """Turns a flag on or off for one person."""

    source = "https://launchdarkly.com/docs/api/feature-flags/patch-feature-flag"

    def result(self) -> tuple[TurnedNow, Writes]:
        return TurnedNow(), Writes(Flags, Flags.Value.KEPT)


class FlagTurned(Answer, code=200):
    key: str


class TurnFlag(Endpoint):
    """Turns a flag on or off for one person."""

    route = "PATCH /api/v2/flags/{project}/{key}"
    by = keeper
    takes = {"key": Turned.key, "person": Turned.person, "value": Turned.value,
             "project": Field(str, one_of=("default",))}
    turned: TurnedNow = From(Turn)
    source = "https://launchdarkly.com/docs/api/feature-flags/patch-feature-flag"

    def result(self) -> FlagTurned:
        match self.turned:
            case TurnedNow():
                return FlagTurned(key=Turned.key)


@fixture(Turned)
def turned_flag(key, person, on=True):
    """A flag turned on for one person, or off."""
    return (yield TurnFlag.by(keeper, key=key, person=person, value="on" if on else "off"))
