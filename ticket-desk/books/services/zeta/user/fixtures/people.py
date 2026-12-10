"""What a caller sends to name a person: the sub, handle or email to look up, and the role an admin
gives. A page asks for the profiles one screen at a time."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from ..model.records import AGENT, CUSTOMER


@dataclass(eq=False)
class Person(Fixture):
    sub: str | None = None
    role: str | None = None

    def __str__(self) -> str:
        return self.sub if self.sub is not None else "(nobody)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Person]:
        return (person("dana", role=AGENT), person("dana", role=CUSTOMER))


def person(sub: str, **fields: Any) -> Person:
    return Person(sub=sub, **fields)


def as_role(sub: str, role: str) -> Person:
    return person(sub, role=role)


def myself() -> Person:
    """A request that names nobody: the caller's own."""
    return Person()


@dataclass(eq=False)
class Page(Fixture):
    role: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return f"page of {self.page_size or 'default'} {self.role or 'users'}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Page]:
        return (Page(page_size=100), Page(role=AGENT, page_size=100))


def page(size: int | None = None, **fields: Any) -> Page:
    return Page(page_size=size, **fields)


def next_page(size: int, after: int, **fields: Any) -> Page:
    """The page that follows the one ending at `after`, with the token the service gave for it."""
    from ..model.tokens import token_for

    return Page(page_size=size, page_token=token_for(after), **fields)
