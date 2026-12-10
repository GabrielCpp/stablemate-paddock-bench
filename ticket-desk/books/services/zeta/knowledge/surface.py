"""The knowledge service as a surface. Every call goes out through `grpcurl` with the caller's token. Each standing
account signs in at the OIDC mock, which issues a token for a handle. After an agent drafts an article, the surface
also reads that article and its tickets after every step, as an agent: the reads the run waits on after a ticket
event, and the rows it compares after every call."""

from __future__ import annotations

import os
import shutil
import urllib.request
from functools import partial
from typing import Any

from ostler.book import Bearer, BookError, Done, Endpoint, Environment, GrpcClient, GrpcSurface, Outcome, Signed

from .delivery import KnowledgeQueue
from .endpoints import CreateArticle, GetArticle, ListArticleTickets
from .fixtures import Article
from .model.cast import ALEX, CAST
from .model.records import ArticleRecord


def grpcurl() -> str:
    return shutil.which("grpcurl") or os.path.expanduser("~/go/bin/grpcurl")


class KnowledgeGrpc(GrpcSurface):
    name = "knowledge"

    def __init__(self, environment: Environment):
        address = environment.address("knowledge")
        super().__init__(GrpcClient(address, hosts={"knowledge": address}, binary=grpcurl()))
        self.oidc = environment.address("oidc")
        if isinstance(environment.delivery, KnowledgeQueue):
            environment.delivery.real = lambda model_id: self.client.ids.real(ArticleRecord, model_id)
        self.standing: tuple[Endpoint, ...] = ()
        for actor in CAST:
            self.client.hold(actor, Bearer(), Signed(partial(self.token_of, actor.handle)))

    def token_of(self, handle: str) -> str:
        """The token the OIDC mock issues for a standing account."""
        try:
            with urllib.request.urlopen(f"{self.oidc}/tokens/{handle}", timeout=10) as answer:
                return answer.read().decode().strip()
        except OSError as failed:
            raise BookError(f"the OIDC mock at {self.oidc} issued no token for {handle}: {failed}") from failed

    def follow(self, watch: tuple[Endpoint, ...]) -> None:
        super().follow(watch)
        self.standing = tuple(watch)

    def restore(self) -> None:
        """Nothing to put back: every cell writes articles of its own and leaves everyone else's as it found them.
        The reads of the last cell's articles end with it."""
        self.watch = self.standing

    def perform(self, step: Any) -> Outcome:
        outcome = super().perform(step)
        made = getattr(step, "body_value", None)
        if isinstance(step, CreateArticle) and isinstance(outcome, Done) and isinstance(made, Article) and made.id is not None \
                and not any(getattr(w, "body_value", None) is made for w in self.watch):
            self.watch = (*self.watch, GetArticle(made, by=ALEX), ListArticleTickets(made, by=ALEX))
        return outcome
