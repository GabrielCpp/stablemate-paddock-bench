"""The audit log as the model holds it: the events the cells and journeys of this run placed on the bus."""

from __future__ import annotations

from datetime import datetime, time, timezone

from ostler.book import Collection, State, Unique

from .records import AuditEventRecord


class AuditLog(State):
    events = Collection(AuditEventRecord, Unique("id"))

    def now(self) -> datetime:
        """The model's stand-in for the service's clock: noon UTC of the model's day. The book places no event within a
        day of a window's edge, so the hour the service reads its clock never changes an answer."""
        return datetime.combine(self.today, time(12), tzinfo=timezone.utc)

    def placed(self) -> int:
        return len(self.events)

    def rows(self) -> tuple[AuditEventRecord, ...]:
        return tuple(sorted(self.events, key=AuditEventRecord.order))
