"""What each call and each thing the SLA service hears does to its state.

The calls read and write policies, read one ticket's clock, and read the desk's figures. Everything else the service
does, it does when it hears of a ticket: the ticket service announces each change on the bus, and the service starts,
pauses, resumes, stops, restarts or retargets the ticket's two timers. Its clock warns and breaches timers as time
passes, and a breach raises the ticket's priority once."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Code, Create, Defect, Delete, Show, Transaction, Update

from . import rules
from .records import (CANCELLED, FINAL, OPEN, PENDING, PRIORITIES, RESOLUTION, RESOLVED, RESPONSE, SET_BY_THE_CLOCK,
                      TRIAGED, AtRiskEntry, AtRiskList, AttainmentList, PolicyList, PolicyRecord, TeamAttainment,
                      TicketSlaRecord, TimerState, policy_key)
from .state import SlaDesk
from ..fixtures.policies import PolicyChange, PolicyName
from ..fixtures.queries import AtRisk, Attainment
from ..fixtures.tickets import Ticket
from ..events import SlaBreachWarning, SlaBreached

SERVICE = "sla/service/service.go::"
EVENTS = "sla/service/events.go::"
TIMER = "sla/domain/timer.go::Timer."
DOMAIN = "sla/domain/timer.go::"
CALLER = (SERVICE + "Service.staff", "internal/userdir/userdir.go::Directory.Caller")
HEARD = (EVENTS + "Service.Apply", EVENTS + "Service.apply", EVENTS + "Service.update", EVENTS + "Service.transition",
         EVENTS + "Service.agentAction", EVENTS + "Service.policyFor", EVENTS + "Service.Sync", EVENTS + "stateOf",
         SERVICE + "group", "sla/app/tickets.go::ticketClient.Sync", "sla/app/tickets.go::stamp",
         TIMER + "Pause", TIMER + "Resume", TIMER + "Stop", TIMER + "Restart", TIMER + "Retarget", TIMER + "Schedule",
         DOMAIN + "StopsResponse", DOMAIN + "Resolve")
ESCALATED = (EVENTS + "Service.Escalate", EVENTS + "raised", "sla/app/tickets.go::ticketClient.Get",
             "sla/app/tickets.go::ticketClient.SetPriority", "sla/app/tickets.go::enumName",
             "sla/store/store.go::Store.MarkEscalated")


def _handle(by: Actor | None) -> str:
    return getattr(by, "handle", "") or ""


def stops_response(status: str) -> bool:
    return status not in (OPEN, TRIAGED)


def _stop(t: TimerState) -> TimerState:
    if t.stopped:
        return t
    return replace(t, running=False, stopped=True, stopped_at=SET_BY_THE_CLOCK)


def _pause(t: TimerState) -> TimerState:
    return replace(t, running=False) if t.active else t


def _resume(t: TimerState) -> TimerState:
    return replace(t, running=True) if not t.running and not t.stopped else t


def _restart(t: TimerState) -> TimerState:
    return replace(t, stopped=False, stopped_at=None, running=True) if t.stopped else t


def heard(s: SlaDesk, rec: TicketSlaRecord, *, to_status: str | None = None, agent: bool = False,
          priority: str | None = None, category: str | None = None, team: str | None = None) -> TicketSlaRecord:
    """What one announced change does to a ticket's timers: a status moves each timer, an agent's action stops the
    response timer, a new category or priority retargets every timer still going, and the team is copied over."""
    new_priority = priority or rec.priority
    new_category = category or rec.category
    retarget = new_priority != rec.priority or new_category != rec.category
    policy = s.resolve(new_category, new_priority)
    out = []
    for t in rec.timers():
        if to_status:
            if to_status == PENDING:
                t = _pause(t)
            elif to_status in FINAL:
                t = _stop(t)
            else:
                if t.kind == RESOLUTION and rec.status == RESOLVED:
                    t = _restart(t)
                t = _resume(t)
        if t.kind == RESPONSE and ((to_status and stops_response(to_status)) or agent):
            t = _stop(t)
        if retarget and not t.stopped:
            target = policy.first_response_minutes if t.kind == RESPONSE else policy.resolution_minutes
            t = replace(t, target_minutes=target)
        out.append(t)
    return replace(rec, response=out[0], resolution=out[1], status=to_status or rec.status, priority=new_priority,
                   category=new_category, team_id=rec.team_id if team is None else team)


def _changed(s: SlaDesk, before: TicketSlaRecord, after: TicketSlaRecord) -> Transaction:
    if after == before:
        return Transaction()
    return Transaction(Update(s.tickets, before.ticket_id, after))


def _agent(handle: str | None) -> bool:
    return handle not in (None, "", "casey", "dana") and not (handle or "").startswith("svc:")


class ReadPolicies(Action[Any, SlaDesk]):
    """Staff read every policy, in the order of category and priority."""

    rules = (rules.not_signed_in, rules.staff_only,)
    source = (SERVICE + "Service.ListPolicies", *CALLER)

    @staticmethod
    def reduce(a: Any, s: SlaDesk, by: Actor | None) -> Show:
        return Show(PolicyList(tuple(s.listed_policies())))


class ReadPolicy(Action[PolicyName, SlaDesk]):
    """Staff read the policy of one category and priority."""

    accept = PolicyName
    rules = (rules.not_signed_in, rules.staff_only, rules.no_policy)
    source = (SERVICE + "Service.GetPolicy", *CALLER)

    @staticmethod
    def reduce(a: PolicyName, s: SlaDesk, by: Actor | None) -> Show:
        return Show(s.policy(policy_key(a.category or "", a.priority or "")))


class WritePolicy(Action[PolicyChange, SlaDesk]):
    """An admin writes the targets of one category and priority, a new policy or over the old one. A flag left out
    is off."""

    accept = PolicyChange
    rules = (rules.not_signed_in, rules.admin_only, rules.unknown_category_or_priority, rules.minutes_out_of_order)
    source = (SERVICE + "Service.UpsertPolicy", SERVICE + "contains", "internal/userdir/userdir.go::Caller.IsAdmin",
              "internal/userdir/userdir.go::Directory.Caller", DOMAIN + "NewPolicy")

    @staticmethod
    def reduce(a: PolicyChange, s: SlaDesk, by: Actor | None) -> Transaction:
        t = a.policy
        record = PolicyRecord(policy_key(t.category, t.priority), t.category, t.priority, t.first_response_minutes,
                              t.resolution_minutes, bool(t.notify_team_lead), bool(t.raise_priority))
        if s.policy(record.key) is None:
            return Transaction(Create(s.policies, record), says=(record,))
        return Transaction(Update(s.policies, record.key, record), says=(record,))


class RemovePolicy(Action[PolicyName, SlaDesk]):
    """An admin removes the policy of one category and priority. Tickets of that pair then fall back to another
    policy of their priority."""

    accept = PolicyName
    rules = (rules.not_signed_in, rules.admin_only, rules.no_policy)
    source = (SERVICE + "Service.DeletePolicy", "internal/userdir/userdir.go::Directory.Caller")

    @staticmethod
    def reduce(a: PolicyName, s: SlaDesk, by: Actor | None) -> Transaction:
        return Transaction(Delete(s.policies, policy_key(a.category or "", a.priority or "")), says=())


class ReadClock(Action[Ticket, SlaDesk]):
    """Anyone reads the two timers of a ticket: staff any ticket, a customer only their own."""

    accept = Ticket
    defects = (Defect[Ticket, SlaDesk](
        "an empty ticket id reads the timers of no ticket",
        lambda a, s, by: not a.ticket_id and getattr(by, "staff", False), Code.OK, over=rules.no_timers,
        why="the service started timers for ticket.changed events that named no ticket: DISAGREEMENTS.md, entry 1"),)
    rules = (rules.not_signed_in, rules.ticket_not_found, rules.not_their_ticket, rules.no_timers)
    source = (SERVICE + "Service.GetTicketSla", SERVICE + "group", "sla/app/tickets.go::ticketClient.Get",
              "sla/app/tickets.go::enumName", "internal/userdir/userdir.go::Caller.IsStaff")

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Show:
        return Show(s.ticket(a.ticket_id))


def _at_risk(a: AtRisk, s: SlaDesk) -> list[AtRiskEntry]:
    window = a.within_minutes if a.within_minutes and a.within_minutes > 0 else 60
    found = []
    for rec in s.tickets:
        if a.team_id and rec.team_id != a.team_id:
            continue
        for t in rec.timers():
            if t.active and t.target_minutes <= window:
                found.append((t.target_minutes, rec.opened, AtRiskEntry(rec, t.kind)))
    return [entry for _, _, entry in sorted(found, key=lambda f: (f[0], f[1]))]


class ListTimersAtRisk(Action[AtRisk, SlaDesk]):
    """Staff list the running timers due within a window, an hour when none is given, soonest first."""

    accept = AtRisk
    rules = (rules.not_signed_in, rules.staff_only,)
    source = (SERVICE + "Service.ListAtRisk", SERVICE + "group", *CALLER, TIMER + "Remaining")

    @staticmethod
    def reduce(a: AtRisk, s: SlaDesk, by: Actor | None) -> Show:
        return Show(AtRiskList(tuple(_at_risk(a, s))))


def _day(text: str | None) -> date | None:
    if not text:
        return None
    return datetime.fromisoformat(text.replace("Z", "+00:00")).date()


def _covers_today(a: Attainment, today: date) -> bool:
    start, end = _day(a.from_), _day(a.to)
    return (start is None or start <= today) and (end is None or end > today)


def _attainment(a: Attainment, s: SlaDesk) -> list[TeamAttainment]:
    label = "custom" if a.from_ or a.to else (a.period if a.period in ("day", "month") else "week")
    if not _covers_today(a, s.today):
        return []
    rows: dict[str, list[int]] = {}
    for rec in s.tickets:
        name = rec.team_id or "unassigned"
        if a.team_id and name != a.team_id:
            continue
        for t in rec.timers():
            if not t.stopped:
                continue
            counts = rows.setdefault(name, [0, 0, 0, 0])
            slot = (0 if t.kind == RESPONSE else 2) + (1 if t.missed else 0)
            counts[slot] += 1
    return [TeamAttainment(name, label, *counts) for name, counts in sorted(rows.items())]


class ReadAttainment(Action[Attainment, SlaDesk]):
    """Staff read, per team, how many timers that stopped within a window met their target and how many missed it."""

    accept = Attainment
    rules = (rules.not_signed_in, rules.staff_only,)
    source = (SERVICE + "Service.GetAttainment", SERVICE + "periodWindow", *CALLER, TIMER + "Missed")

    @staticmethod
    def reduce(a: Attainment, s: SlaDesk, by: Actor | None) -> Show:
        return Show(AttainmentList(tuple(_attainment(a, s))))


class OpenTicket(Action[Ticket, SlaDesk]):
    """The service hears that a ticket opened and starts both its timers on the targets of its policy. When an agent
    opened it, the agent has already spoken to the customer, so the response timer stops at once."""

    accept = Ticket
    source = (EVENTS + "Service.start", EVENTS + "Service.respondsNow", EVENTS + "snapshotTime", *HEARD,
              DOMAIN + "NewTimer", DOMAIN + "Kinds")

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        made = f"ticket-{uuid4().hex[:8]}"
        a.set(ticket_id=made)
        policy = s.resolve(a.category or "", a.priority or "")
        agent = _agent(a.opened_by) and a.opened_by != a.customer
        response = TimerState(RESPONSE, policy.first_response_minutes, running=True, stopped=False)
        if agent:
            response = _stop(response)
        resolution = TimerState(RESOLUTION, policy.resolution_minutes, running=True, stopped=False)
        record = TicketSlaRecord(made, "", response, resolution, a.customer or "", a.category or "",
                                 a.priority or "", OPEN, opened=len(s.tickets))
        return Transaction(Create(s.tickets, record))


def _ticket_of(s: SlaDesk, a: Ticket) -> TicketSlaRecord | None:
    return s.ticket(a.ticket_id)


def _hear(s: SlaDesk, a: Ticket, **change: Any) -> Transaction:
    rec = _ticket_of(s, a)
    if rec is None:
        return Transaction()
    return _changed(s, rec, heard(s, rec, **change))


def _mark_timer(s: SlaDesk, a: Ticket, unless: tuple[str, ...], then=lambda s, rec: rec, **flags: bool) -> Transaction:
    rec = _ticket_of(s, a)
    if rec is None:
        return Transaction()
    kind = a.timer or RESPONSE
    t = rec.timer(kind)
    if not t.active or any(getattr(t, flag) for flag in unless):
        return Transaction()
    return _changed(s, rec, then(s, replace(rec, **{kind: replace(t, **flags)})))


class HandToTeam(Action[Ticket, SlaDesk]):
    """The service hears that an agent handed the ticket to a team. An open ticket becomes triaged; the agent's action
    stops the response timer, and both timers take the team."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        rec = _ticket_of(s, a)
        if rec is None:
            return Transaction()
        to = TRIAGED if rec.status == OPEN else None
        return _changed(s, rec, heard(s, rec, to_status=to, agent=True, team=a.team_id or ""))


class AnswerTicket(Action[Ticket, SlaDesk]):
    """The service hears that an agent wrote on the ticket. That is the first response: the response timer stops."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _hear(s, a, agent=True)


class MoveTicket(Action[Ticket, SlaDesk]):
    """The service hears that an agent moved the ticket to another status. Waiting on the customer pauses the timers
    still going, a resolution stops them, and working on it again resumes them. Every move past triage counts as the
    first response."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _hear(s, a, to_status=a.to_status, agent=True)


class CustomerReplies(Action[Ticket, SlaDesk]):
    """The service hears that the customer wrote on the ticket. A ticket that waited on the customer goes back into
    progress and its resolution timer resumes; any other ticket's timers stay as they are."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        rec = _ticket_of(s, a)
        if rec is None:
            return Transaction()
        if rec.status != PENDING:
            return Transaction()
        return _changed(s, rec, heard(s, rec, to_status="in_progress"))


class ReopenTicket(Action[Ticket, SlaDesk]):
    """The service hears that the customer reopened a resolved ticket. The resolution timer starts again from where it
    stopped; the response timer stays stopped, since the ticket was answered."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _hear(s, a, to_status=OPEN)


class Reprioritise(Action[Ticket, SlaDesk]):
    """The service hears that an agent changed the ticket's priority. The agent's action stops the response timer,
    and each timer still going takes the target of the policy the ticket now falls under."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _hear(s, a, agent=True, priority=a.priority)


class CancelTicket(Action[Ticket, SlaDesk]):
    """The service hears that an agent cancelled the ticket. Both timers stop."""

    accept = Ticket
    source = HEARD

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _hear(s, a, to_status=CANCELLED, agent=True)


def raised(priority: str) -> str:
    at = PRIORITIES.index(priority) if priority in PRIORITIES else -1
    return PRIORITIES[at + 1] if 0 <= at < len(PRIORITIES) - 1 else priority


def escalate(s: SlaDesk, rec: TicketSlaRecord) -> TicketSlaRecord:
    """A breach raises the ticket's priority one step, once, when its policy says so. The ticket service then
    announces the new priority, and every timer still going takes the target of the policy it now falls under."""
    policy = s.resolve(rec.category, rec.priority)
    following = raised(rec.priority)
    if not policy.raise_priority or following == rec.priority or rec.escalated:
        return rec
    return replace(heard(s, rec, priority=following), escalated=True)


class Escalate(Action[Ticket, SlaDesk]):
    """The service hears that a timer of the ticket breached, and raises the ticket's priority."""

    accept = Ticket
    source = (*ESCALATED, *HEARD)

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        rec = _ticket_of(s, a)
        if rec is None:
            return Transaction()
        return _changed(s, rec, escalate(s, rec))


def _detail(a: Ticket, s: SlaDesk) -> dict[str, Any]:
    rec = _ticket_of(s, a)
    return {"ticket_id": a.ticket_id, "timer": a.timer or RESPONSE, "team": rec.team_id if rec else ""}


class ReachWarning(Action[Ticket, SlaDesk]):
    """Four fifths of a running timer's target go by. Nothing a caller reads changes until the clock's next scan."""

    accept = Ticket
    source = (TIMER + "Schedule",)

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return Transaction()


class ReachDue(Action[Ticket, SlaDesk]):
    """A running timer's due time goes by. Nothing a caller reads changes until the clock's next scan."""

    accept = Ticket
    source = (TIMER + "Schedule",)

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return Transaction()


class Warn(Action[Ticket, SlaDesk]):
    """The clock finds a running timer past four fifths of its target and warns once."""

    accept = Ticket
    clock = "four fifths of the timer's target go by"
    emits = (SlaBreachWarning,)
    source = (EVENTS + "Service.Tick", TIMER + "Check", "sla/handlers/clock.go::Clock.tick")

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _mark_timer(s, a, ("warned", "breached"), warned=True)

    @staticmethod
    def announces(event, a, s, by):
        """The ticket, which of its timers is close to breaching, and the team it is in."""
        return _detail(a, s)


class Breach(Action[Ticket, SlaDesk]):
    """The clock finds a running timer past its due time: the timer breaches, and the breach raises the ticket's
    priority once."""

    accept = Ticket
    clock = "the timer's due time goes by"
    emits = (SlaBreached,)
    source = (EVENTS + "Service.Tick", TIMER + "Check", "sla/handlers/clock.go::Clock.tick", *ESCALATED)

    @staticmethod
    def reduce(a: Ticket, s: SlaDesk, by: Actor | None) -> Transaction:
        return _mark_timer(s, a, ("breached",), escalate, warned=True, breached=True)

    @staticmethod
    def announces(event, a, s, by):
        """The ticket, which of its timers breached, and the team it is in."""
        return _detail(a, s)
