"""What another service announces on the bus, one fixture per kind of event the audit ingest hears. A fixture holds
the detail of one event as its emitter builds it; the surface places it on the bus and the ingest writes the entry."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from ostler.book import Fixture

from .names import moment, spoken, unique

Changes = tuple[tuple[str, str, str], ...]


def _changes(changes: Changes) -> list[dict[str, str]]:
    return [{"field": f, "from": before, "to": after} for f, before, after in changes]


@dataclass(eq=False)
class Announced(Fixture):
    """The id is the one the model gives the entry the ingest writes for this event."""

    id: str | None = None

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        raise NotImplementedError


@dataclass(eq=False)
class TicketChange(Announced):
    ticket_id: str = ""
    actor: str = ""
    kind: str = "updated"
    changes: Changes = ()
    request_id: str = ""
    comment_id: str = ""
    comment_author: str = ""
    comment_internal: bool = False
    commented: bool = False
    occurred_at: str = ""

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        detail: dict[str, Any] = {"ticket_id": self.ticket_id, "actor": self.actor, "kind": self.kind,
                                  "changes": _changes(self.changes), "snapshot": {"status": "closed"}}
        if self.request_id:
            detail["request_id"] = self.request_id
        if self.commented:
            detail["comment_id"] = self.comment_id
            detail["comment"] = {"id": self.comment_id, "author": self.comment_author,
                                 "internal": self.comment_internal, "body": "Noted."}
        if self.occurred_at:
            detail["occurred_at"] = self.occurred_at
        return "zeta.dynamostream", "ticket.changed", detail

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["TicketChange"]:
        yield ticket_moved(unique("ticket"), "alex", moment(state.today, -1, 9), "new", "in_progress")

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.actor or '(nobody)'} {self.kind} {self.ticket_id}"


@dataclass(eq=False)
class UserChange(Announced):
    sub: str = ""
    actor: str = ""
    changes: Changes = ()
    request_id: str = ""
    occurred_at: str = ""

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        detail: dict[str, Any] = {"sub": self.sub, "actor": self.actor, "changes": _changes(self.changes), "snapshot": {}}
        if self.request_id:
            detail["request_id"] = self.request_id
        if self.occurred_at:
            detail["occurred_at"] = self.occurred_at
        return "zeta.dynamostream", "user.changed", detail

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["UserChange"]:
        yield profile_changed(unique("user"), "admin", moment(state.today, -1, 9), "phone", "+15550100001", "+15550100009")

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.actor or '(nobody)'} changed user {self.sub}"


@dataclass(eq=False)
class AssetChange(Announced):
    asset_id: str = ""
    actor: str = ""
    changes: Changes = ()
    request_id: str = ""
    occurred_at: str = ""

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        detail: dict[str, Any] = {"asset_id": self.asset_id, "actor": self.actor, "changes": _changes(self.changes),
                                  "snapshot": {}}
        if self.request_id:
            detail["request_id"] = self.request_id
        if self.occurred_at:
            detail["occurred_at"] = self.occurred_at
        return "zeta.dynamostream", "asset.changed", detail

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["AssetChange"]:
        yield asset_changed(unique("asset"), "blair", moment(state.today, -1, 9), "location", "Floor 1", "Floor 2")

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.actor or '(nobody)'} changed asset {self.asset_id}"


@dataclass(eq=False)
class SlaAlert(Announced):
    ticket_id: str = ""
    timer: str = "resolution"
    due: str = ""
    breached: bool = False

    @property
    def detail_type(self) -> str:
        return "sla.breached" if self.breached else "sla.breach_warning"

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        return "zeta.sla", self.detail_type, {"ticket_id": self.ticket_id, "timer": self.timer, "due": self.due,
                                              "team": ""}

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["SlaAlert"]:
        yield sla_warning(unique("ticket"), moment(state.today, 1, 9))

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.ticket_id} {self.timer} timer {'breached' if self.breached else 'about to breach'}"


@dataclass(eq=False)
class NotificationSent(Announced):
    notification_id: str = ""
    recipient: str = ""
    kind: str = ""
    channels: tuple[str, ...] = ()
    ticket_id: str = ""
    asset_id: str = ""

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        detail: dict[str, Any] = {"notification_id": self.notification_id, "recipient": self.recipient,
                                  "kind": self.kind, "channels": list(self.channels)}
        if self.ticket_id:
            detail["ticket_id"] = self.ticket_id
        if self.asset_id:
            detail["asset_id"] = self.asset_id
        return "zeta.notifications", "notification.sent", detail

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["NotificationSent"]:
        yield notified(unique("notification"), "casey", "digest", ("email",))

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.kind} sent to {self.recipient}"


@dataclass(eq=False)
class ReportReady(Announced):
    report_id: str = ""
    kind: str = ""
    recipients: tuple[str, ...] = field(default_factory=tuple)

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        return "zeta.reporting", "report.ready", {"report_id": self.report_id, "kind": self.kind,
                                                  "recipients": list(self.recipients)}

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["ReportReady"]:
        yield report_ready(unique("report"), "weekly")

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.kind} report {self.report_id} ready"


@dataclass(eq=False)
class Upload(Announced):
    key: str = ""
    size: int = 0

    def envelope(self) -> tuple[str, str, dict[str, Any]]:
        return "zeta.attachment", "Object Created", {"bucket": {"name": "attachments"},
                                                     "object": {"key": self.key, "size": self.size}}

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Upload"]:
        yield uploaded(unique("attachments/ticket") + "/screen.png", 2048)

    def __str__(self) -> str:
        return spoken(self.said())

    def said(self) -> str:
        return f"{self.key} uploaded"


def ticket_opened(ticket: str, actor: str, at: str, title: str) -> TicketChange:
    return TicketChange(ticket_id=ticket, actor=actor, kind="created", changes=(("status", "", "new"), ("title", "", title)),
                        occurred_at=at)


def ticket_moved(ticket: str, actor: str, at: str, was: str, now: str, request_id: str = "") -> TicketChange:
    return TicketChange(ticket_id=ticket, actor=actor, kind="updated", changes=(("status", was, now),),
                        request_id=request_id, occurred_at=at)


def ticket_noted(ticket: str, actor: str, at: str, comment_id: str, internal: bool) -> TicketChange:
    return TicketChange(ticket_id=ticket, actor=actor, kind="commented", commented=True, comment_id=comment_id,
                        comment_author=actor, comment_internal=internal, occurred_at=at)


def profile_changed(sub: str, actor: str, at: str, field_name: str, was: str, now: str) -> UserChange:
    return UserChange(sub=sub, actor=actor, changes=((field_name, was, now),), occurred_at=at)


def asset_changed(asset: str, actor: str, at: str, field_name: str, was: str, now: str) -> AssetChange:
    return AssetChange(asset_id=asset, actor=actor, changes=((field_name, was, now),), occurred_at=at)


def sla_warning(ticket: str, due: str) -> SlaAlert:
    return SlaAlert(ticket_id=ticket, timer="resolution", due=due)


def sla_breach(ticket: str, due: str) -> SlaAlert:
    return SlaAlert(ticket_id=ticket, timer="first_response", due=due, breached=True)


def notified(notification: str, recipient: str, kind: str, channels: tuple[str, ...], ticket: str = "",
             asset: str = "") -> NotificationSent:
    return NotificationSent(notification_id=notification, recipient=recipient, kind=kind, channels=channels,
                            ticket_id=ticket, asset_id=asset)


def report_ready(report: str, kind: str) -> ReportReady:
    return ReportReady(report_id=report, kind=kind)


def uploaded(key: str, size: int) -> Upload:
    return Upload(key=key, size=size)
