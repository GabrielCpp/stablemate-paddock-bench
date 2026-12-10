"""What a phone sends to register for push and to leave it. A push token is the phone's own, so the book names one per
person it ever registers; the surface takes every one of them back before a cell."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture

PHONES = {"dana": "book-phone-dana", "casey": "book-phone-casey", "alex": "book-phone-alex"}


@dataclass(eq=False)
class Phone(Fixture):
    platform: str | None = None
    push_token: str | None = None
    app_version: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Phone]:
        token = PHONES.get(getattr(by, "handle", ""))
        if token is None:
            return
        yield phone(token)
        yield phone(token).but(platform="windows")


def phone(token: str, platform: str = "android", version: str = "2.4.0") -> Phone:
    return Phone(platform=platform, push_token=token, app_version=version)


def phone_of(handle: str, platform: str = "android", version: str = "2.4.0") -> Phone:
    return phone(PHONES[handle], platform, version)


def forgotten(token: str) -> Phone:
    """The request that unregisters a phone: its push token alone."""
    return Phone(push_token=token)
