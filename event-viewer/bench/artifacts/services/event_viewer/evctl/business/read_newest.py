from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, Condition, From, Gives, Impossible, OneOf, Unreachable, Unseen
from services.event_viewer.viewer.model.stored_events import Event
from services.event_viewer.viewer.read_events import (
    EventsDetailUnknown,
    EventsListed,
    EventsWithDetail,
    NoEvents,
    NoEventsDetailUnknown,
    ReadEvents,
    SignInUnavailable,
    StoreUnavailable,
    Unauthorized,
)


class ViewerSilent(Gives):
    pass


class NotAList(Gives):
    pass


class TokenRefused(Gives):
    pass


class StoreDown(Gives):
    pass


class SignInDown(Gives):
    pass


class AllEvents(Gives):
    empty: bool


class FilteredEvents(Gives):
    events: Literal["those of the type", "none"]


class ReadNewest(Action):
    """Asks the viewer for its newest events, and keeps only those of one type when it is given."""

    type Outcome = (
        ViewerSilent | NotAList | TokenRefused | StoreDown | SignInDown | AllEvents | FilteredEvents | Impossible)
    type: Literal["every type", "in the list", "only past the cut", "nowhere"] = OneOf(
        "every type", "in the list", "only past the cut", "nowhere",
        alone="the person types it", code="evctl/main.go::list")
    answer: Literal["empty", "listed", "unauthorized", "store unavailable", "sign-in unavailable", "unreachable"] = From(
        ReadEvents, Unreachable,
        collapse={
            "empty": (NoEvents, NoEventsDetailUnknown),
            "listed": (EventsListed, EventsWithDetail, EventsDetailUnknown),
            "unauthorized": (Unauthorized,),
            "store unavailable": (StoreUnavailable,),
            "sign-in unavailable": (SignInUnavailable,),
            "unreachable": (Unreachable,),
        },
        code="evctl/main.go::list")
    body: Literal["a list of events", "not a list of events"] = Condition(
        {"a list of events": Event,
         "not a list of events": Unseen(why="the viewer only answers lists", kind="runtime")},
        code="evctl/main.go::list")
    source = "evctl/main.go::list"

    def result(self) -> ReadNewest.Outcome:
        if self.answer == "unreachable":
            return ViewerSilent()
        if self.answer == "unauthorized":
            return TokenRefused()
        if self.answer == "store unavailable":
            return StoreDown()
        if self.answer == "sign-in unavailable":
            return SignInDown()
        if self.body == "not a list of events":
            return NotAList()
        empty = self.answer == "empty"
        if self.type == "every type":
            return AllEvents(empty=empty)
        if self.type == "in the list" and empty:
            return Impossible("an empty list holds no type")
        if self.type == "only past the cut" and empty:
            return Impossible("nothing was cut")
        return FilteredEvents(events="those of the type" if self.type == "in the list" else "none")
