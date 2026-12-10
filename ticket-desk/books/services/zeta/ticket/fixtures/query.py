"""What a caller sends to list or search tickets. A filter a fixture leaves None is left out, which the service reads
as no filter."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ostler.book import Fixture


@dataclass(eq=False)
class Query(Fixture):
    """ListTickets: every filter is optional and all of them must match."""

    statuses: tuple[str, ...] | None = None
    category: str | None = None
    priority: str | None = None
    assignee_id: str | None = None
    team_id: str | None = None
    tag: str | None = None
    customer_id: str | None = None
    created_after: str | None = None
    created_before: str | None = None
    sort: str | None = None
    descending: bool | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return " ".join(f"{k}={v}" for k, v in vars(self).items() if v is not None and k != "id") or "everything"


@dataclass(eq=False)
class Mine(Fixture):
    """ListMyTickets: only the page."""

    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return f"page of {self.page_size}" if self.page_size else "first page"


@dataclass(eq=False)
class Search(Fixture):
    query: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return repr(self.query)


def filed_under(tag: str, **fields: Any) -> Query:
    return Query(tag=tag, **fields)


def search(text: str, **fields: Any) -> Search:
    return Search(query=text, **fields)
