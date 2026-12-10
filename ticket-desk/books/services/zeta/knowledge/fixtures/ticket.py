"""A ticket of the ticket service as the knowledge service hears of it: its id and the articles it cites now and
cited before the change. The book types the ticket's id. The article it cites is an article this book made."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from .article import Article


@dataclass(eq=False)
class Citation(Fixture):
    ticket_id: str | None = None
    cites: tuple[Article, ...] = field(default_factory=tuple)
    cited_before: tuple[Article, ...] = field(default_factory=tuple)

    def __str__(self) -> str:
        now = ", ".join(str(a) for a in self.cites) or "no article"
        return f"ticket {self.ticket_id} cites {now}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable["Citation"]:
        for record in state.articles:
            cited = Article.of(record)
            yield opened("TD-EX-1", cited)
            yield recited("TD-EX-1", (cited,))


def opened(ticket_id: str, *cites: Article) -> Citation:
    """A ticket opened with these articles attached."""
    return Citation(ticket_id=ticket_id, cites=cites)


def recited(ticket_id: str, before: tuple[Article, ...], *cites: Article) -> Citation:
    """A ticket whose attached articles went from `before` to `cites`."""
    return Citation(ticket_id=ticket_id, cites=cites, cited_before=before)
