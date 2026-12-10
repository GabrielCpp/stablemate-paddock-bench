"""What a reader asks the catalogue: a filtered list, a search, the suggestions for a ticket being written. Every
question names a topic the asking cell tagged its own articles with, so the answer holds the cell's articles and the
articles of nobody else."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Fixture

from ..model.paging import token_for


@dataclass(eq=False)
class Listing(Fixture):
    category: str | None = None
    status: str | None = None
    tag: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return " ".join(f"{k}={v}" for k, v in vars(self).items() if v is not None and k != "id") or "everything"


@dataclass(eq=False)
class Query(Fixture):
    query: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return f"search {self.query!r}" + (f" page of {self.page_size}" if self.page_size else "")


@dataclass(eq=False)
class Suggestion(Fixture):
    title: str | None = None
    category: str | None = None

    def __str__(self) -> str:
        return f"suggest for {self.title!r}" + (f" in {self.category}" if self.category else "")


def page_after(rows: int) -> str:
    """The token of the page that starts after the first `rows` rows."""
    return token_for(rows)
