"""What a caller sends to read the log."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Fixture

from ..model.log import token_at
from ..model.records import AuditEventRecord
from .names import spoken


@dataclass(eq=False)
class Query(Fixture):
    """A list request. A field left None is left out, which the service reads as no filter."""

    object_kind: str | None = None
    object_id: str | None = None
    actor: str | None = None
    action: str | None = None
    from_: str | None = None
    to: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Query"]:
        """Each object the state holds events of, read whole; each actor's trail; the last seven days by one id."""
        seen: set[tuple[str, str]] = set()
        for e in state.events:
            if (e.object_kind, e.object_id) not in seen:
                seen.add((e.object_kind, e.object_id))
                yield Query(object_kind=e.object_kind, object_id=e.object_id)
                yield Query(object_id=e.object_id)
            yield Query(actor=e.actor)
        if not seen:
            yield Query(object_kind="user", object_id="nobody")

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        said = [f"{k.rstrip('_')}={v}" for k, v in vars(self).items() if v is not None and k != "page_token"]
        return "events " + (" ".join(said) or "of the last seven days")


@dataclass(eq=False)
class EventKey(Fixture):
    """A read of one event, named under the object it is about."""

    object_kind: str | None = None
    object_id: str | None = None
    event_id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["EventKey"]:
        for e in state.events:
            yield key_of(e)

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"event {self.event_id} of {self.object_kind} {self.object_id}"


@dataclass(eq=False)
class Window(Fixture):
    """An export request: the window of events to stream."""

    from_: str | None = None
    to: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Window"]:
        yield Window()


def of_object(kind: str, ident: str, **filters: object) -> Query:
    return Query(object_kind=kind, object_id=ident, **filters)


def by_actor(actor: str, **filters: object) -> Query:
    return Query(actor=actor, **filters)


def page_after(query: Query, offset: int, size: int) -> Query:
    """The same list asked again from `offset`, with the token the service gave for that page."""
    return query.but(page_size=size, page_token=token_at(offset))


def key_of(record: AuditEventRecord) -> EventKey:
    return EventKey(object_kind=record.object_kind, object_id=record.object_id, event_id=record.id)
