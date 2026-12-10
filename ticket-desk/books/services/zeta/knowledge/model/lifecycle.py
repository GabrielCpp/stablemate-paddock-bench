"""The lifecycle of an article. A scene drafts one article under the topic `kb` and moves it along: published,
archived, rated by a customer, cited by a ticket. Each column aims one call, or one ticket event, at that article, as
an agent or as a customer. The run mints `kb` again for every cell, so a cell's lists, searches and suggestions see
its own article and no article another cell wrote."""

from __future__ import annotations

from datetime import date
from typing import Callable, Iterator, cast

from ostler.book import Axes, Impossible, Scene

from ..endpoints import (ArchiveArticle, CreateArticle, GetArticle, ListArticleTickets, ListArticles, PublishArticle,
                         RateArticle, SearchArticles, SuggestArticles, UpdateArticle)
from ..fixtures import Article, Edit, Listing, Query, Suggestion, Vote, article, opened, recited
from ..outside import ATicketChangesItsArticles, ATicketCitesArticles
from .cast import ALEX, CASEY, MORGAN
from .records import PUBLISHED, ArticleRecord
from .state import Knowledge

TODAY = date(2026, 11, 19)
TOPIC = "kb"
TICKET = "TD-KB-1"


def _draft(today: date) -> Iterator[object]:
    yield CreateArticle(article(TOPIC), by=ALEX)


def _published(today: date) -> Iterator[object]:
    a = article(TOPIC)
    yield CreateArticle(a, by=ALEX)
    yield PublishArticle(a, by=ALEX)


def _archived(today: date) -> Iterator[object]:
    a = article(TOPIC)
    yield CreateArticle(a, by=ALEX)
    yield PublishArticle(a, by=ALEX)
    yield ArchiveArticle(a, by=ALEX)


def _rated(today: date) -> Iterator[object]:
    a = article(TOPIC)
    yield CreateArticle(a, by=ALEX)
    yield PublishArticle(a, by=ALEX)
    yield RateArticle(Vote(a, True), by=CASEY)


def _cited(today: date) -> Iterator[object]:
    a = article(TOPIC)
    yield CreateArticle(a, by=ALEX)
    yield PublishArticle(a, by=ALEX)
    yield ATicketCitesArticles(opened(TICKET, a))


SCENES = (
    Scene("(none)", "no article carries the topic", lambda today: ()),
    Scene("draft", "Alex has drafted an article; customers cannot see it", _draft),
    Scene("published", "the article is published and nobody has rated it or cited it", _published),
    Scene("archived", "the article was published, then archived", _archived),
    Scene("rated", "the article is published and Casey said it helped", _rated),
    Scene("cited", f"the article is published and ticket {TICKET} cites it", _cited),
)


def first_article(model: Knowledge) -> ArticleRecord | None:
    """The article the scene is about: the first one drafted, whatever happened to it since."""
    return next(iter(model.articles), None)


def _on_article(build: Callable[[Knowledge, Article], object]) -> Callable[[Knowledge], object]:
    def aim(model: Knowledge) -> object:
        record = first_article(model)
        return build(model, Article.of(record)) if record else Impossible("no article has been drafted to aim at")

    return aim


ACTIONS: dict[str, Callable[[Knowledge], object]] = {
    "draft another": lambda m: CreateArticle(article(TOPIC, title="Reconnect a dropped monitor"), by=ALEX),
    "draft as a customer": lambda m: CreateArticle(article(TOPIC), by=CASEY),
    "edit its title": _on_article(lambda m, a: UpdateArticle(Edit(a, title="Restart the dock before the laptop"), by=MORGAN)),
    "edit as a customer": _on_article(lambda m, a: UpdateArticle(Edit(a, title="My own fix"), by=CASEY)),
    "publish": _on_article(lambda m, a: PublishArticle(a, by=ALEX)),
    "archive": _on_article(lambda m, a: ArchiveArticle(a, by=ALEX)),
    "read as an agent": _on_article(lambda m, a: GetArticle(a, by=MORGAN)),
    "read as a customer": _on_article(lambda m, a: GetArticle(a, by=CASEY)),
    "list the topic as an agent": lambda m: ListArticles(Listing(tag=TOPIC), by=ALEX),
    "list the topic as a customer": lambda m: ListArticles(Listing(tag=TOPIC), by=CASEY),
    "search the topic as a customer": lambda m: SearchArticles(Query(query=TOPIC), by=CASEY),
    "suggest for the topic": lambda m: SuggestArticles(Suggestion(title=TOPIC, category="hardware"), by=CASEY),
    "rate as a customer": _on_article(lambda m, a: RateArticle(Vote(a, True), by=CASEY)),
    "rate as an agent": _on_article(lambda m, a: RateArticle(Vote(a, False), by=MORGAN)),
    "list its tickets": _on_article(lambda m, a: ListArticleTickets(a, by=ALEX)),
    "list its tickets as a customer": _on_article(lambda m, a: ListArticleTickets(a, by=CASEY)),
    "on: a ticket cites it": _on_article(lambda m, a: ATicketCitesArticles(opened("TD-KB-2", a))),
    "on: the ticket stops citing it": _on_article(lambda m, a: ATicketChangesItsArticles(recited(TICKET, (a,)))),
}


def state_of(model: Knowledge, entity: object) -> str:
    record = cast(ArticleRecord, entity)
    if record.status != PUBLISHED:
        return record.status.removeprefix("ARTICLE_STATUS_").lower()
    if record.linked_tickets:
        return "cited"
    if any(r.article_id == record.id for r in model.ratings):
        return "rated"
    return "published"


def told_apart(model: Knowledge) -> str:
    record = first_article(model)
    return state_of(model, record) if record else "(none)"


MATRICES = (
    Axes[Knowledge]("article", TODAY, SCENES, ACTIONS, told_apart, state_of=state_of, entities=lambda m: m.articles),
)
