"""What the audit service keeps: one entry per event it heard on the bus, and the page a list answers with."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar
from datetime import datetime, timezone

SOURCE = "audit/domain/event.go::"


@dataclass(frozen=True)
class AuditEventRecord:
    """One audited happening, as the ingest wrote it. `at` is the moment the event says it occurred, or None where the
    event carried no moment and the bus stamped it on arrival. `seq` is the order the book placed events in, which is
    the order the bus stamps them. `origin` is the bus source the event came from, which the answer calls `source`."""

    id: str
    actor: str
    action: str
    object_kind: str
    object_id: str
    before_json: str
    after_json: str
    request_id: str
    origin: str
    at: str | None
    seq: int

    source: ClassVar[tuple[str, ...]] = (SOURCE + "Event", SOURCE + "Event.Reindex", SOURCE + "ObjectPK",
                                         SOURCE + "TimeSK", SOURCE + "Day", "audit/store/store.go::Store.Put",
                                         "audit/store/store.go::Spec")

    def moment(self, now: datetime) -> datetime:
        return instant(self.at) if self.at else now

    def order(self) -> tuple[bool, str, int]:
        return (self.at is None, self.at or "", self.seq)


class AuditedObject:
    """A ticket, user, asset, notification, report or attachment as another service names it. The audit service stores
    none of them; it files each event under the object's kind and id."""

    source: ClassVar[tuple[str, ...]] = ("audit/domain/event.go::ObjectPK",)


class Request:
    """A request another service served, named by the id its caller sent or the gateway gave it."""

    source: ClassVar[tuple[str, ...]] = ("audit/domain/event.go::Translate",)


@dataclass(frozen=True)
class AuditPage:
    """One page of a listing and the token of the next one, empty on the last."""

    events: tuple[AuditEventRecord, ...]
    next_page_token: str


def instant(text: str) -> datetime:
    moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)
