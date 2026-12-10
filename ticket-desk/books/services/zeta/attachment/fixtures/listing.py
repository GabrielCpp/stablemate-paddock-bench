"""What a caller sends to list attachments: an owner, or the ids of attachments they hold."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from ..model.cast import CASEYS_TICKET
from ..model.records import DRAFT, TICKET
from .upload import Upload


@dataclass(eq=False)
class Listing(Fixture):
    owner_kind: str | None = None
    owner_id: str | None = None
    ids: tuple[str, ...] | None = None

    def __str__(self) -> str:
        if self.ids:
            return f"{len(self.ids)} id(s)"
        return f"{self.owner_kind or '?'} {self.owner_id or '?'}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable["Listing"]:
        """Casey's ticket, the caller's drafts, and every attachment the state keeps by id."""
        yield of_ticket(CASEYS_TICKET)
        if by is not None:
            yield drafts_of(by.handle)
        kept = tuple(a.id for a in state.attachments)
        if kept:
            yield cls(ids=kept)


def by_ids(*uploads: Upload) -> Listing:
    """The attachments these uploads started, by the ids the service gave them."""
    return Listing(ids=tuple(u.attachment_id or "" for u in uploads))


def of_ticket(ticket_id: str) -> Listing:
    return Listing(owner_kind=TICKET, owner_id=ticket_id)


def drafts_of(owner_id: str) -> Listing:
    return Listing(owner_kind=DRAFT, owner_id=owner_id)


def of_owner(owner_kind: str, owner_id: str) -> Listing:
    return Listing(owner_kind=owner_kind, owner_id=owner_id)
