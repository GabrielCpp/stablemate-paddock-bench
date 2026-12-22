from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, From, Gives, OneOf, Writes
from services.event_viewer.viewer.model.stored_events import Event, StoredEvents


class Refused(Gives):
    why: str


class CannotBeKept(Gives):
    pass


class KeptBefore(Gives):
    pass


class KeptNow(Gives):
    pass


class StoreEvent(Action):
    """Keeps an event once, however often it is delivered."""

    type Outcome = Refused | CannotBeKept | KeptBefore | KeptNow
    message: Literal["an event", "not JSON", "no id", "no source", "no detail-type", "a detail that is no object"] = OneOf(
        "an event", "not JSON", "no id", "no source", "no detail-type", "a detail that is no object",
        of=Event, code=("viewer/message.go::Parse", "viewer/message.go::validate"))
    event: StoredEvents.Value | Literal["cannot be kept"] = From(
        StoredEvents, "cannot be kept", code="viewer/store.go::Put")
    source = "viewer/message.go::Process"

    def result(self) -> Refused | CannotBeKept | KeptBefore | tuple[KeptNow, Writes]:
        if self.message == "not JSON":
            return Refused(why="<why it is not JSON>")
        if self.message == "a detail that is no object":
            return Refused(why="detail must be a JSON object")
        if self.message != "an event":
            return Refused(why="id, source and detail-type are required")
        if self.event == "cannot be kept":
            return CannotBeKept()
        if self.event == "kept":
            return KeptBefore()
        return KeptNow(), Writes(StoredEvents, "kept")
