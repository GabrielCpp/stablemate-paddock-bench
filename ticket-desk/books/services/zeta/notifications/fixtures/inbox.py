"""What a person sends to read and mark their inbox."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from ..model.paging import token_for


@dataclass(eq=False)
class Page(Fixture):
    page_size: int | None = None
    page_token: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Page]:
        yield cls()
        yield cls(page_size=1)


def page(size: int | None = None) -> Page:
    return Page(page_size=size)


def after(seen: int, size: int) -> Page:
    """The page that starts past the first `seen` notifications, by the token the service would issue for it."""
    return Page(page_size=size, page_token=token_for(seen))


def garbled(size: int | None = None) -> Page:
    """A page token the service never issued: text that is no base64 offset."""
    return Page(page_size=size, page_token="not a page token")


@dataclass(eq=False)
class Pick(Fixture):
    ids: tuple[str, ...] = ()

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Pick]:
        handle = getattr(by, "handle", "")
        mine = [n.id for n in state.notifications.where(recipient_id=handle)]
        if mine:
            yield cls(ids=(mine[-1],))
        theirs = [n.id for n in state.notifications if n.recipient_id != handle]
        if theirs:
            yield cls(ids=(theirs[-1],))
        yield cls(ids=())


def pick(*ids: str) -> Pick:
    return Pick(ids=tuple(ids))


def notes_of(handle: str, *events: Any) -> Pick:
    """The notifications these events brought `handle`, by the ids the model gave them when it heard each event."""
    return Pick(ids=tuple((getattr(e, "notified", None) or {}).get(handle, "") for e in events))


def all_page() -> Page:
    """The read the watch takes: the largest page the service gives, which holds what one world made."""
    return Page(page_size=100)
