"""The events other services publish that the dispatcher hears, one fixture per detail type, written as the publisher
writes it. `notified` is the book's own: the model writes there the id it gave each recipient's notification."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from ostler.book import Actor, Fixture


@dataclass(eq=False)
class Change(Fixture):
    field: str = ""
    from_: str = ""
    to: str = ""

    def wire(self) -> dict[str, str]:
        return {"field": self.field, "from": self.from_, "to": self.to}


@dataclass(eq=False)
class Comment(Fixture):
    id: str = "comment-1"
    author: str = ""
    internal: bool = False
    body: str = ""
    mentions: tuple[str, ...] = ()

    def wire(self) -> dict[str, Any]:
        out: dict[str, Any] = {"id": self.id, "author": self.author, "internal": self.internal, "body": self.body}
        if self.mentions:
            out["mentions"] = list(self.mentions)
        return out


@dataclass(eq=False)
class Snapshot(Fixture):
    title: str = ""
    customer_id: str = ""
    assignee_id: str = ""
    watcher_ids: tuple[str, ...] = ()

    def wire(self) -> dict[str, Any]:
        return {"title": self.title, "customer_id": self.customer_id, "assignee_id": self.assignee_id,
                "watcher_ids": list(self.watcher_ids)}


@dataclass(eq=False)
class TicketChange(Fixture):
    ticket_id: str = ""
    actor: str = ""
    kind: str = "updated"
    changes: tuple[Change, ...] = ()
    comment: Comment | None = None
    snapshot: Snapshot = field(default_factory=Snapshot)
    notified: dict[str, str] | None = None

    def wire(self) -> dict[str, Any]:
        out: dict[str, Any] = {"ticket_id": self.ticket_id, "actor": self.actor, "kind": self.kind,
                               "changes": [c.wire() for c in self.changes], "snapshot": self.snapshot.wire()}
        if self.comment is not None:
            out["comment"] = self.comment.wire()
            out["comment_id"] = self.comment.id
        return out

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[TicketChange]:
        yield opened("TD-9101", "Printer jams on every job", customer="dana", by="dana")


def ticket(ticket_id: str, title: str, customer: str, assignee: str = "", watchers: tuple[str, ...] = ()) -> Snapshot:
    return Snapshot(title=title, customer_id=customer, assignee_id=assignee, watcher_ids=watchers)


def opened(ticket_id: str, title: str, customer: str, by: str, assignee: str = "", watchers: tuple[str, ...] = ()) -> TicketChange:
    return TicketChange(ticket_id=ticket_id, actor=by, kind="created", snapshot=ticket(ticket_id, title, customer, assignee, watchers))


def commented(ticket_id: str, title: str, customer: str, by: str, body: str, assignee: str = "",
              watchers: tuple[str, ...] = (), internal: bool = False, mentions: tuple[str, ...] = ()) -> TicketChange:
    return TicketChange(ticket_id=ticket_id, actor=by, kind="comment",
                        comment=Comment(author=by, internal=internal, body=body, mentions=mentions),
                        snapshot=ticket(ticket_id, title, customer, assignee, watchers))


def updated(ticket_id: str, title: str, customer: str, by: str, assignee: str = "", watchers: tuple[str, ...] = (),
            moves: tuple[Change, ...] = ()) -> TicketChange:
    return TicketChange(ticket_id=ticket_id, actor=by, kind="updated", changes=moves,
                        snapshot=ticket(ticket_id, title, customer, assignee, watchers))


def moved(field_name: str, before: str, after: str) -> Change:
    return Change(field=field_name, from_=before, to=after)


@dataclass(eq=False)
class SlaTimer(Fixture):
    ticket_id: str = ""
    timer: str = "resolution"
    due: str = "2026-01-01T00:00:00Z"
    team: str = ""
    assignee: str = ""
    title: str = ""
    notified: dict[str, str] | None = None

    def wire(self) -> dict[str, Any]:
        out: dict[str, Any] = {"ticket_id": self.ticket_id, "timer": self.timer, "due": self.due, "team": self.team}
        if self.assignee:
            out["assignee"] = self.assignee
        if self.title:
            out["title"] = self.title
        return out

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[SlaTimer]:
        yield timer("TD-9201", "VPN drops every hour", team="network", assignee="blair")


def timer(ticket_id: str, title: str, team: str, assignee: str = "", which: str = "resolution") -> SlaTimer:
    return SlaTimer(ticket_id=ticket_id, timer=which, team=team, assignee=assignee, title=title)


@dataclass(eq=False)
class Handover(Fixture):
    asset_id: str = ""
    actor: str = ""
    changes: tuple[Change, ...] = ()
    name: str = ""
    notified: dict[str, str] | None = None

    def wire(self) -> dict[str, Any]:
        return {"asset_id": self.asset_id, "actor": self.actor, "changes": [c.wire() for c in self.changes],
                "snapshot": {"name": self.name}}

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Handover]:
        yield handed("AS-9301", "Loan laptop", to="dana", by="admin")


def handed(asset_id: str, name: str, to: str, by: str, before: str = "") -> Handover:
    return Handover(asset_id=asset_id, actor=by, changes=(Change(field="holder_id", from_=before, to=to),), name=name)


@dataclass(eq=False)
class ReportDone(Fixture):
    report_id: str = ""
    kind: str = ""
    recipients: tuple[str, ...] = ()
    notified: dict[str, str] | None = None

    def wire(self) -> dict[str, Any]:
        return {"report_id": self.report_id, "kind": self.kind, "recipients": list(self.recipients)}

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[ReportDone]:
        yield report("RP-9401", "weekly-backlog", ("morgan",))


def report(report_id: str, kind: str, recipients: tuple[str, ...]) -> ReportDone:
    return ReportDone(report_id=report_id, kind=kind, recipients=recipients)
