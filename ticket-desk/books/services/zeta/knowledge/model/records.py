"""What the knowledge service keeps: articles, the rating each person gives an article, and the tickets that cite an
article. An article's status is its state, read straight off the answer. The service stamps `created_at` and
`updated_at` with its own clock, so the model keeps an order in their place: `made` stands for the article's id, which
the service counts up, and `touched` for its last save."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

DRAFT = "ARTICLE_STATUS_DRAFT"
PUBLISHED = "ARTICLE_STATUS_PUBLISHED"
ARCHIVED = "ARTICLE_STATUS_ARCHIVED"
UNSPECIFIED = "ARTICLE_STATUS_UNSPECIFIED"
STATUSES = (UNSPECIFIED, DRAFT, PUBLISHED, ARCHIVED)

CATEGORIES = ("hardware", "software", "access", "network", "other")

DOMAIN = "knowledge/domain/article.go::"
STORE = "knowledge/store/store.go::"


@dataclass(frozen=True)
class ArticleRecord:
    """One article. Agents write it as a draft, publish it for customers and archive it when it no longer holds."""

    source: ClassVar[tuple[str, ...]] = (
        DOMAIN + "Article", DOMAIN + "Article.Reindex", DOMAIN + "ArticlePK", DOMAIN + "ValidCategory",
        DOMAIN + "ValidStatus", STORE + "Spec", STORE + "New", STORE + "Store.NextID", STORE + "Store.Create",
        STORE + "Store.Get", STORE + "Store.Exists", STORE + "Store.Save", STORE + "Store.All", STORE + "Store.add",
        "knowledge/app/seed.go::Container.Seed",
    )

    id: str
    title: str
    body: str
    category: str
    tags: tuple[str, ...]
    status: str
    author_id: str
    helpful: int = 0
    unhelpful: int = 0
    linked_tickets: int = 0
    made: int = 0
    touched: int = 0

    def carries(self, topic: str) -> bool:
        return topic.lower() in self.tags

    def __str__(self) -> str:
        return f"{self.title} [{self.status.removeprefix('ARTICLE_STATUS_').lower()}]"


@dataclass(frozen=True)
class RatingRecord:
    """One person's vote on one article, helpful or not. The service keeps one per person and article."""

    source: ClassVar[tuple[str, ...]] = (DOMAIN + "Rating", DOMAIN + "NewRating", STORE + "Store.Rate", STORE + "Store.Ratings")

    key: str
    article_id: str
    sub: str
    helpful: bool


@dataclass(frozen=True)
class TicketLinkRecord:
    """One ticket citing one article. The service counts the links on the article as `linked_tickets`."""

    source: ClassVar[tuple[str, ...]] = (DOMAIN + "TicketLink", DOMAIN + "NewTicketLink", STORE + "Store.Link",
                                         STORE + "Store.Unlink", STORE + "Store.Tickets")

    key: str
    article_id: str
    ticket_id: str


class Topic:
    """A word the book puts in an article's tags and then asks for: the tag a list filters on, the query a search
    reads and the title a suggestion matches. The run mints each one, so a cell finds the articles it wrote and no
    other."""

    source: ClassVar[tuple[str, ...]] = (DOMAIN + "Article.HasTag", DOMAIN + "Tokens", DOMAIN + "Article.Score")


class Account:
    """A person's account at the desk, known here by the sub the identity provider gives it."""

    source: ClassVar[tuple[str, ...]] = ("knowledge/service/service.go::Service.staff",)


class TicketRef:
    """A ticket of the ticket service, known here only by the id a ticket event carries."""

    source: ClassVar[tuple[str, ...]] = ("knowledge/handlers/links.go::Links.Handle",)


@dataclass(frozen=True)
class ArticlePage:
    articles: tuple[ArticleRecord, ...]
    next_page_token: str


@dataclass(frozen=True)
class Suggestions:
    articles: tuple[ArticleRecord, ...]


@dataclass(frozen=True)
class TicketList:
    ticket_ids: tuple[str, ...]
