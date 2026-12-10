"""What a person sends to change how they are told about things: some notification kinds, each with
its push and its text switch, and the language and time zone of their messages. A field left out
keeps what the person had."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture


@dataclass(frozen=True)
class Choice:
    kind: str
    push: bool
    sms: bool


@dataclass(eq=False)
class Settings(Fixture):
    kinds: tuple[Choice, ...] | None = None
    locale: str | None = None
    time_zone: str | None = None


@dataclass(eq=False)
class Prefs(Fixture):
    preferences: Settings | None = None

    def __str__(self) -> str:
        kinds = ", ".join(c.kind for c in (self.preferences.kinds or ())) if self.preferences else ""
        return kinds or "(no kind)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Prefs]:
        return (quiet("ticket.comment"),)


def prefs(*kinds: Choice, **fields: Any) -> Prefs:
    return Prefs(preferences=Settings(kinds=kinds or None, **fields))


def quiet(kind: str) -> Prefs:
    """No push and no text for one kind."""
    return prefs(Choice(kind, False, False))


def texted(kind: str) -> Prefs:
    return prefs(Choice(kind, True, True))


def speaking(locale: str, time_zone: str | None = None) -> Prefs:
    return prefs(locale=locale, time_zone=time_zone)
