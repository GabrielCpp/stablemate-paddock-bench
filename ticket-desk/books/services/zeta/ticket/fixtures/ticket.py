"""A ticket as a caller opens it. `ticket` is the base factory; each variant fills one thing in and passes the rest
through. A fixture never holds an id the service issues: CreateTicket answers it and the fixture learns it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ostler.book import Fixture

from ..model.records import CRITICAL, HARDWARE, HIGH, LOW, NORMAL, SOFTWARE

TITLE_MAX = 200
DESCRIPTION_MAX = 8000


@dataclass(eq=False)
class Ticket(Fixture):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    priority: str | None = None
    on_behalf_of: str | None = None
    asset_ids: tuple[str, ...] | None = None
    attachment_ids: tuple[str, ...] | None = None
    tags: tuple[str, ...] | None = None
    id: str | None = None

    def __str__(self) -> str:
        return self.title.strip() if self.title and self.title.strip() else "(untitled)"


def ticket(title: str = "Laptop will not start", **fields: Any) -> Ticket:
    fields.setdefault("description", "The screen stays black after the update.")
    fields.setdefault("category", HARDWARE)
    return Ticket(title=title, **fields)


def software(title: str = "Mail client crashes on attachments", **fields: Any) -> Ticket:
    return ticket(title, category=SOFTWARE, description="It closes as soon as a PDF opens.", **fields)


def tagged(*tags: str, **fields: Any) -> Ticket:
    return ticket(tags=tags, **fields)


def with_assets(*assets: str, **fields: Any) -> Ticket:
    return ticket(asset_ids=assets, **fields)


def for_customer(customer: str, **fields: Any) -> Ticket:
    """An agent opens it on behalf of a customer."""
    return ticket(on_behalf_of=customer, **fields)


def urgent(**fields: Any) -> Ticket:
    return ticket(priority=CRITICAL, **fields)


def raised(**fields: Any) -> Ticket:
    return ticket(priority=HIGH, **fields)


def minor(**fields: Any) -> Ticket:
    return ticket(priority=LOW, **fields)


def plain(**fields: Any) -> Ticket:
    return ticket(priority=NORMAL, **fields)


def untitled(**fields: Any) -> Ticket:
    return ticket(title="   ", **fields)


def long_title(**fields: Any) -> Ticket:
    return ticket(title="x" * (TITLE_MAX + 1), **fields)


def uncategorised(**fields: Any) -> Ticket:
    return Ticket(title="Something is wrong", description="", **fields)
