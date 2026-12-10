"""What happens to the knowledge service from the ticket service: a ticket is opened citing articles, or an agent
changes the articles a ticket cites. The ticket table's stream announces each change on the bus, and the service's
`links` handler hears it from its queue."""

from __future__ import annotations

from typing import Any

from ostler.book import Arrange

from .events import TicketChanged
from .fixtures import Citation
from .model import actions

LINKS = "knowledge/handlers/links.go::"
HEARD = (LINKS + "Links.Handle", LINKS + "split", LINKS + "NewLinks", LINKS + "Links.Run",
         "knowledge/app/container.go::Container.LinksRunner", "knowledge/app/commands.go::NewRootCmd",
         "knowledge/store/store.go::Store.Link", "knowledge/store/store.go::Store.Unlink")


def _ids(articles: Any) -> list[str]:
    return [a.id or "" for a in articles]


class TicketChange(Arrange[Citation]):
    """The ticket service announces a ticket whose articles changed. The kind and the actor say which change."""

    carries = actions.HearTicketChanged
    heard = TicketChanged
    reads = ("ticket_id", "kind", "changes", "snapshot.article_ids")
    source = HEARD
    actor = ""
    kind = ""

    def changes(self, cited: Citation) -> list[dict[str, Any]]:
        return []

    def detail(self, model: Any) -> dict[str, Any]:
        cited = self.of
        assert cited is not None
        return {"ticket_id": cited.ticket_id, "actor": self.actor, "kind": self.kind, "changes": self.changes(cited),
                "snapshot": {"article_ids": _ids(cited.cites)}}


class ATicketCitesArticles(TicketChange):
    does = "Someone opens a ticket with articles attached. Each article it cites gains the ticket."
    actor = "casey"
    kind = "created"


class ATicketChangesItsArticles(TicketChange):
    does = ("An agent changes the articles attached to a ticket. An article it cites now gains the ticket, and the "
            "article it cited before and no longer does loses it.")
    actor = "alex"
    kind = "updated"

    def changes(self, cited: Citation) -> list[dict[str, Any]]:
        assert len(cited.cited_before) <= 1
        before = ",".join(sorted(_ids(cited.cited_before)))
        return [{"field": "article_ids", "from": before, "to": ",".join(sorted(_ids(cited.cites)))}]


OUTSIDE = (ATicketCitesArticles, ATicketChangesItsArticles)
