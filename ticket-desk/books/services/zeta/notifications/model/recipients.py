"""Who the dispatcher notifies of each event, with what words, and on which channels. Each function follows the one of
the same purpose in the service's domain package."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Iterable

from .cast import LEADS, PEOPLE
from .records import NotificationRecord

KINDS = ("ticket.assigned", "ticket.status", "ticket.comment", "ticket.mention",
         "sla.breach_warning", "sla.breached", "asset.assigned", "report.ready")


@dataclass(frozen=True)
class Target:
    recipient: str
    kind: str
    title: str
    body: str
    ticket_id: str = ""
    asset_id: str = ""


def _unique(items: Iterable[str]) -> list[str]:
    out: list[str] = []
    for item in items:
        if item and item not in out:
            out.append(item)
    return out


def _staff(sub: str) -> bool:
    person = PEOPLE.get(sub)
    return person is not None and person.staff


def ticket_targets(ev: Any) -> list[Target]:
    snap = ev.snapshot
    tid = ev.ticket_id
    parties = _unique([snap.customer_id, snap.assignee_id, *snap.watcher_ids])
    picked: dict[str, Target] = {}

    def add(sub: str, kind: str, title: str, body: str) -> None:
        if not sub or sub == ev.actor or sub in picked:
            return
        picked[sub] = Target(sub, kind, title, body, ticket_id=tid)

    if ev.kind == "comment":
        comment = ev.comment
        if comment is None:
            return []
        for sub in _unique(comment.mentions):
            if comment.internal and not _staff(sub):
                continue
            add(sub, "ticket.mention", f"You were mentioned on {tid}", comment.body)
        for sub in parties:
            if comment.internal and not _staff(sub):
                continue
            add(sub, "ticket.comment", f"New comment on {tid}", comment.body)
    elif ev.kind == "created":
        for sub in parties:
            add(sub, "ticket.status", f"{tid} was opened", snap.title)
    else:
        assignee = next((c for c in ev.changes if c.field == "assignee_id"), None)
        if assignee is not None and assignee.to:
            add(assignee.to, "ticket.assigned", f"{tid} was assigned to you", snap.title)
        status = next((c for c in ev.changes if c.field == "status"), None)
        if status is not None:
            for sub in parties:
                add(sub, "ticket.status", f"{tid} is now {status.to}", snap.title)
    return sorted(picked.values(), key=lambda t: t.recipient)


def team_lead(team: str) -> str:
    return LEADS.get(team, "")


def sla_targets(ev: Any, warning: bool) -> list[Target]:
    kind, verb = ("sla.breach_warning", "is about to breach") if warning else ("sla.breached", "breached")
    picked: dict[str, Target] = {}
    for sub in (team_lead(ev.team), ev.assignee):
        if sub:
            picked[sub] = Target(sub, kind, f"{ev.ticket_id} {ev.timer} timer {verb}", ev.title, ticket_id=ev.ticket_id)
    return sorted(picked.values(), key=lambda t: t.recipient)


def asset_targets(ev: Any) -> list[Target]:
    holder = next((c for c in ev.changes if c.field == "holder_id"), None)
    if holder is None or not holder.to or holder.to == ev.actor:
        return []
    return [Target(holder.to, "asset.assigned", f"{ev.asset_id} was assigned to you", ev.name, asset_id=ev.asset_id)]


def report_targets(ev: Any) -> list[Target]:
    picked = {sub: Target(sub, "report.ready", f"Report {ev.report_id} is ready", ev.kind) for sub in ev.recipients}
    return sorted(picked.values(), key=lambda t: t.recipient)


def requested_targets(ev: Any, actor: str) -> list[Target]:
    picked: dict[str, Target] = {}
    for sub in ev.recipient_ids or ():
        if not sub or sub == actor:
            continue
        picked[sub] = Target(sub, ev.kind or "", ev.title or "", ev.body or "", ticket_id=ev.ticket_id or "",
                             asset_id=ev.asset_id or "")
    return sorted(picked.values(), key=lambda t: t.recipient)


def preference(sub: str, kind: str) -> tuple[bool, bool]:
    """Push and SMS for a kind, as the user service's defaults give them: push for every known kind, SMS for a
    customer's ticket kinds, nothing for a kind the user service does not know."""
    person = PEOPLE[sub]
    if kind not in KINDS:
        return False, False
    return True, person.role == "customer" and kind.startswith("ticket.")


def channels(sub: str, kind: str, phones: int) -> tuple[str, ...]:
    push, sms = preference(sub, kind)
    out = ["in_app"]
    if push and phones > 0:
        out.append("push")
    if sms and PEOPLE[sub].phone:
        out.append("sms")
    return tuple(out)


def notification_id(event: str, recipient: str) -> str:
    return hashlib.sha256(f"{event}|{recipient}".encode()).hexdigest()[:32]


def delivered(s: Any, event: str, targets: Iterable[Target]) -> list[NotificationRecord]:
    """The rows the dispatcher writes: one per target the user service knows. A recipient it does not know gets nothing."""
    at = f"{s.today.isoformat()}T00:00:00Z"
    rows = []
    for t in targets:
        if t.recipient not in PEOPLE:
            continue
        phones = len(s.devices.where(owner=t.recipient))
        rows.append(NotificationRecord(notification_id(event, t.recipient), t.recipient, t.kind, t.title, t.body,
                                       t.ticket_id, t.asset_id, channels(t.recipient, t.kind, phones), False, at))
    return rows
