"""An article as an agent sends it, and the edits and votes that name one. `article` is the base factory: a short
how-to in one category, tagged with one topic. Every other function fills one thing in and passes the rest through.
A fixture never holds an id the service issued: the article learns it from the answer to its creation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable
from uuid import uuid4

from ostler.book import Actor, Fixture

TITLE_MAX = 200
BODY_MAX = 20000
TAGS_MAX = 10

TITLE = "Restart a frozen dock"
BODY = "Unplug the dock for ten seconds, plug it back in and wait for the screens to wake."


@dataclass(eq=False)
class Article(Fixture):
    title: str | None = None
    body: str | None = None
    category: str | None = None
    tags: tuple[str, ...] | None = None
    id: str | None = None
    article_id: str | None = None

    def __post_init__(self) -> None:
        if self.article_id is None:
            self.article_id = self.id

    def __setattr__(self, name: str, value: Any) -> None:
        super().__setattr__(name, value)
        if name == "id":
            super().__setattr__("article_id", value)

    def __str__(self) -> str:
        return self.title if self.title and self.title.strip() else "(untitled)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable["Article"]:
        yield article("kb")
        for record in state.articles:
            yield cls.of(record)


def article(topic: str = "kb", title: str = TITLE, body: str = BODY, category: str = "hardware", **fields: Any) -> Article:
    return Article(title=title, body=body, category=category, tags=(topic,), **fields)


def tagged(*topics: str, **fields: Any) -> Article:
    return article(**fields).set(tags=topics)


def blank_title(topic: str = "kb", **fields: Any) -> Article:
    return article(topic, title="   ", **fields)


def too_long_title(topic: str = "kb", **fields: Any) -> Article:
    return article(topic, title="x" * (TITLE_MAX + 1), **fields)


def blank_body(topic: str = "kb", **fields: Any) -> Article:
    return article(topic, body="  ", **fields)


def stranger(**fields: Any) -> Article:
    """An article nobody drafted: an id the service never issued."""
    return article(title="An article nobody wrote", **fields).set(id=f"KB-{uuid4().hex[:8]}")


def too_many_tags(**fields: Any) -> Article:
    return tagged(*(f"t{n}" for n in "0123456789a"), **fields)


@dataclass(eq=False)
class Edit(Fixture):
    """A change to an article. A field left out keeps what the article holds."""

    article: Article | None = None
    title: str | None = None
    body: str | None = None
    category: str | None = None
    tags: tuple[str, ...] | None = None
    article_id: str | None = None

    def __post_init__(self) -> None:
        if self.article_id is None and self.article is not None:
            self.article_id = self.article.id

    def __str__(self) -> str:
        changed = ", ".join(k for k in ("title", "body", "category", "tags") if getattr(self, k) is not None)
        return f"{self.article} ({changed or 'nothing'})"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable["Edit"]:
        for record in state.articles:
            yield cls(Article.of(record), title="Restart the dock before the laptop")


@dataclass(eq=False)
class Vote(Fixture):
    """A reader's verdict on an article: it helped, or it did not."""

    article: Article | None = None
    helpful: bool = True
    article_id: str | None = None

    def __post_init__(self) -> None:
        if self.article_id is None and self.article is not None:
            self.article_id = self.article.id

    def __str__(self) -> str:
        return f"{self.article} {'helped' if self.helpful else 'did not help'}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable["Vote"]:
        for record in state.articles:
            yield cls(Article.of(record), True)
