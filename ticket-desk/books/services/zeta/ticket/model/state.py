"""The ticket service's state: the tickets the run made, their comments and their history. The model keeps no seeded
ticket: the seed ages from the moment it is written and every cell reads only the tickets it opened. The gate every
zeta service shares turns away a call that names no caller before the service reads anything."""

from __future__ import annotations

import base64
from typing import Hashable, Sequence, TypeVar

from ostler.book import Collection, State, Unique

from ...shared.answers import not_signed_in
from .records import CommentRecord, HistoryRecord, TicketRecord

T = TypeVar("T")

DEFAULT_PAGE = 25
MAX_PAGE = 100
URL_SAFE = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_")


class Desk(State):
    tickets = Collection(TicketRecord, Unique("id"))
    comments = Collection(CommentRecord, Unique("id"))
    history = Collection(HistoryRecord, Unique("key"))

    rules = (not_signed_in,)

    def rows(self) -> tuple[object, ...]:
        return ()

    def key(self) -> Hashable:
        """The state as the planner compares it: every record the run made. No watch read lists them, so `rows` is
        empty and cannot tell two states apart."""
        return (type(self).__name__, tuple(self.tickets), tuple(self.comments), tuple(self.history))

    def next_touch(self) -> int:
        return max((t.touched for t in self.tickets), default=0) + 1

    def next_seq(self) -> int:
        return max((r.seq for r in (*self.comments, *self.history)), default=0) + 1


def token_at(offset: int) -> str:
    """The page token the service issues, `internal/pagination`: the offset of the next page, `o:<n>` in unpadded
    url-safe base64."""
    return base64.urlsafe_b64encode(f"o:{offset}".encode()).decode().rstrip("=")


def offset_of(token: str | None) -> int | None:
    """The offset a page token names, 0 for none, or None when the service cannot read it."""
    if not token:
        return 0
    if len(token) % 4 == 1 or any(c not in URL_SAFE for c in token):
        return None
    try:
        raw = base64.b64decode(token + "=" * (-len(token) % 4), altchars=b"-_", validate=True).decode()
    except (ValueError, UnicodeDecodeError):
        return None
    if not raw.startswith("o:"):
        return None
    digits = raw[2:]
    if not digits.isdigit():
        return None
    return int(digits)


def page_size(requested: int | None) -> int:
    if not requested or requested <= 0:
        return DEFAULT_PAGE
    return min(requested, MAX_PAGE)


def page(items: Sequence[T], size: int | None, token: str | None) -> tuple[tuple[T, ...], str | None]:
    """One page and the token of the next, or no token on the last page."""
    offset = offset_of(token) or 0
    limit = page_size(size)
    if offset >= len(items):
        return (), None
    end = offset + limit
    if end >= len(items):
        return tuple(items[offset:]), None
    return tuple(items[offset:end]), token_at(end)
