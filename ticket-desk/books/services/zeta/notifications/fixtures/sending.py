"""What another service sends to have people notified. `notified` is no part of the message: the model writes there the
id it gave each recipient's notification, and the surface pairs each with the id the app derives from the event."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture


@dataclass(eq=False)
class Notify(Fixture):
    recipient_ids: tuple[str, ...] | None = None
    kind: str | None = None
    title: str | None = None
    body: str | None = None
    ticket_id: str | None = None
    asset_id: str | None = None
    actor_id: str | None = None
    notified: dict[str, str] | None = None

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Notify]:
        yield notify(("dana",), "Your loan laptop is ready at the desk")
        yield notify(("dana",), "").but(title="")


def notify(recipients: tuple[str, ...], title: str, kind: str = "desk.message", body: str = "") -> Notify:
    return Notify(recipient_ids=recipients, kind=kind, title=title, body=body)


def about_ticket(notice: Notify, ticket_id: str) -> Notify:
    return notice.set(ticket_id=ticket_id)


def about_asset(notice: Notify, asset_id: str) -> Notify:
    return notice.set(asset_id=asset_id)
