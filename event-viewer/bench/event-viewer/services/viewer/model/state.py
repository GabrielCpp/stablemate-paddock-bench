"""The events the viewer stores, newest first."""

from __future__ import annotations

from ostler.book import Collection, State, Unique

from .records import EventRecord, Row
from .rules import UNAUTHORIZED


class EventLog(State):
    rules = (UNAUTHORIZED,)
    events = Collection(EventRecord, Unique("id"))

    def rows(self) -> tuple[object, ...]:
        return ()

    def row(self, entity: EventRecord) -> Row:
        """An event as a reader the flag is on for sees it listed."""
        return Row(entity.id, entity.type, entity.sent_from, entity.detail)
