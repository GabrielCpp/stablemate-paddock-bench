"""The events the viewer stores, newest first."""

from __future__ import annotations

from ostler.book import Collection, State, Unique

from .records import EventRecord
from .rules import UNAUTHORIZED


class EventLog(State):
    rules = (UNAUTHORIZED,)
    events = Collection(EventRecord, Unique("id"))

    def rows(self) -> tuple[object, ...]:
        return ()
