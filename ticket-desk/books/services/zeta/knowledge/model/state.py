"""The knowledge service holds articles, ratings and ticket links in one table. It answers every call only once the
caller shows a token: the interceptor turns away a call without one before the service reads anything."""

from __future__ import annotations

from ostler.book import Code, Collection, Endpoint, Index, Rule, State, Unique

from .records import ArticleRecord, RatingRecord, TicketLinkRecord, TicketList


class Knowledge(State):
    articles = Collection(ArticleRecord, Unique("id"))
    ratings = Collection(RatingRecord, Unique("key"), Index("article_id"))
    links = Collection(TicketLinkRecord, Unique("key"), Index("article_id"))

    def rows(self) -> tuple[object, ...]:
        """Each article drafted, in the order it was drafted, with the tickets that cite it: what an agent reads back."""
        out: list[object] = []
        for record in self.articles:
            out.append(record)
            out.append(TicketList(tuple(sorted(link.ticket_id for link in self.links if link.article_id == record.id))))
        return tuple(out)


NOT_SIGNED_IN = Rule[Endpoint, Knowledge]("missing credentials", lambda call, s, by: bool(getattr(type(call), "auth", ())) and by is None,
                                          Code.UNAUTHENTICATED,
                                          why="Every service of the desk checks the identity provider's token itself, before the call reaches the articles.")


class Serving(Knowledge):
    rules = (NOT_SIGNED_IN,)
