"""Two matrices. The policies are shared records keyed by category and priority: the seeded ones, one tightened, one
added and one removed, against every call that reads or writes them. A ticket's clock is a record the play opens: its
timers running, answered, waiting on the customer and resolved, against the reads of the clock and of the desk, and
against each thing that happens to the ticket at the ticket service.

A column that moves the ticket only where the ticket service takes that move: it refuses to move an open ticket to
waiting or resolved, a triaged one to resolved, a resolved one anywhere but back open, and it reopens only a resolved
ticket."""

from __future__ import annotations

from datetime import date
from typing import Any, Callable

from ostler.book import Axes, Impossible, Scene

from ..endpoints import DeletePolicy, GetAttainment, GetPolicy, GetTicketSla, ListAtRisk, ListPolicies, UpsertPolicy
from ..fixtures import (WEEK, asked, handed_to, kept_by, last_month, named, on, opened, raised_to, response_of, solved,
                        taken_on, terms, within)
from ..outside import Answers, Cancels, Escalates, HandsToTeam, Moves, Opens, Reopens, Replies, Reprioritises
from .cast import ADMIN, ALEX, CASEY, DANA
from .records import IN_PROGRESS, OPEN, PENDING, RESOLVED, SEEDED_POLICIES, TRIAGED, TicketSlaRecord, policy_key
from .state import SlaDesk

TODAY = date(2026, 11, 19)
TEAM = "desk"
TITLE = "Laptop will not start"

HARDWARE_NORMAL = policy_key("hardware", "normal")
HARDWARE_HIGH = policy_key("hardware", "high")
SEEDED = {p.key: p for p in SEEDED_POLICIES}

POLICY_SCENES = (
    Scene("as seeded", "every policy is as the seed wrote it", lambda today: ()),
    Scene("tightened", "hardware/normal is held to 60 and 480 minutes",
          lambda today: (UpsertPolicy(terms("hardware", "normal", 60, 480), by=ADMIN),)),
    Scene("added", "hardware/high has a policy of its own, 45 and 300 minutes",
          lambda today: (UpsertPolicy(terms("hardware", "high", 45, 300), by=ADMIN),)),
    Scene("removed", "hardware/normal has no policy",
          lambda today: (DeletePolicy(named("hardware", "normal"), by=ADMIN),)),
)


def policies_told_apart(m: SlaDesk) -> str:
    if m.policy(HARDWARE_NORMAL) is None:
        return "removed"
    if m.policy(HARDWARE_HIGH) is not None:
        return "added"
    return "as seeded" if m.policy(HARDWARE_NORMAL) == SEEDED[HARDWARE_NORMAL] else "tightened"


POLICY_ACTIONS = {
    "list, by an agent": lambda m: ListPolicies(by=ALEX),
    "list, by a customer": lambda m: ListPolicies(by=CASEY),
    "read hardware/normal, by an agent": lambda m: GetPolicy(named("hardware", "normal"), by=ALEX),
    "read hardware/normal, by a customer": lambda m: GetPolicy(named("hardware", "normal"), by=CASEY),
    "read hardware/high, by an agent": lambda m: GetPolicy(named("hardware", "high"), by=ALEX),
    "tighten hardware/normal, by the admin": lambda m: UpsertPolicy(terms("hardware", "normal", 60, 480), by=ADMIN),
    "tighten hardware/normal, by an agent": lambda m: UpsertPolicy(terms("hardware", "normal", 60, 480), by=ALEX),
    "write an unknown category": lambda m: UpsertPolicy(terms("printers", "normal", 60, 480), by=ADMIN),
    "write a resolution shorter than the response": lambda m: UpsertPolicy(terms("hardware", "normal", 120, 60), by=ADMIN),
    "add hardware/high": lambda m: UpsertPolicy(terms("hardware", "high", 45, 300), by=ADMIN),
    "remove hardware/high": lambda m: DeletePolicy(named("hardware", "high"), by=ADMIN),
    "remove hardware/normal": lambda m: DeletePolicy(named("hardware", "normal"), by=ADMIN),
    "remove hardware/normal, by an agent": lambda m: DeletePolicy(named("hardware", "normal"), by=ALEX),
}


def _running(today: date):
    yield _opens()


def _opens():
    return Opens(opened(TITLE))


def _answered(today: date):
    opening = _opens()
    yield opening
    yield HandsToTeam(handed_to(opening.input(), TEAM))


def _waiting(today: date):
    opening = _opens()
    yield opening
    ticket = opening.input()
    yield HandsToTeam(handed_to(ticket, TEAM))
    yield Moves(asked(ticket))


def _resolved(today: date):
    opening = _opens()
    yield opening
    ticket = opening.input()
    yield HandsToTeam(handed_to(ticket, TEAM))
    yield Moves(taken_on(ticket))
    yield Moves(solved(ticket))


CLOCK_SCENES = (
    Scene("(none)", "the play opened no ticket", lambda today: ()),
    Scene("running", f"{TITLE!r} is open and both its timers run", _running),
    Scene("answered", f"{TITLE!r} was handed to the team {TEAM}: its response timer stopped, its resolution timer runs",
          _answered),
    Scene("waiting", f"{TITLE!r} waits on its customer: its resolution timer is paused", _waiting),
    Scene("resolved", f"{TITLE!r} is resolved: both its timers stopped", _resolved),
)


def clock_scene(m: SlaDesk, rec: TicketSlaRecord) -> str:
    if rec.resolution.stopped:
        return "resolved"
    if rec.paused:
        return "waiting"
    if rec.response.stopped:
        return "answered"
    return "running"


def clock_told_apart(m: SlaDesk) -> str:
    first = next(iter(m.tickets), None)
    return "(none)" if first is None else clock_scene(m, first)


def _on_ticket(make: Callable[[TicketSlaRecord], Any]) -> Callable[[SlaDesk], Any]:
    def build(m: SlaDesk) -> Any:
        record = next(iter(m.tickets), None)
        if record is None:
            return Impossible("the play opened no ticket to aim at")
        return make(record)
    return build


def _moving(to: str, takes: tuple[str, ...]) -> Callable[[SlaDesk], Any]:
    def make(rec: TicketSlaRecord) -> Any:
        if rec.status not in takes:
            return Impossible(f"the ticket service refuses to move a ticket from {rec.status} to {to}")
        return Moves(on(rec).but(to_status=to))
    return _on_ticket(make)


def _reopening(rec: TicketSlaRecord) -> Any:
    if rec.status != RESOLVED:
        return Impossible(f"the ticket service reopens only a resolved ticket, and this one is {rec.status}")
    return Reopens(on(rec))


CLOCK_ACTIONS = {
    "read, by staff": _on_ticket(lambda r: GetTicketSla(on(r), by=ALEX)),
    "read, by its customer": _on_ticket(lambda r: GetTicketSla(on(r), by=CASEY)),
    "read, by another customer": _on_ticket(lambda r: GetTicketSla(on(r), by=DANA)),
    "list at risk in its team, within a week": lambda m: ListAtRisk(within(WEEK, TEAM), by=ALEX),
    "list at risk in its team, within a minute": lambda m: ListAtRisk(within(1, TEAM), by=ALEX),
    "list at risk, by a customer": lambda m: ListAtRisk(within(WEEK, TEAM), by=CASEY),
    "attainment of its team this week": lambda m: GetAttainment(kept_by(TEAM), by=ALEX),
    "attainment of its team a month back": lambda m: GetAttainment(last_month(TEAM, m.today), by=ALEX),
    "attainment, by a customer": lambda m: GetAttainment(kept_by(TEAM), by=CASEY),
    "on: an agent answers": _on_ticket(lambda r: Answers(on(r))),
    "on: the agent takes it on": _moving(IN_PROGRESS, (OPEN, TRIAGED, PENDING)),
    "on: the agent asks the customer": _moving(PENDING, (TRIAGED, IN_PROGRESS)),
    "on: resolved": _moving(RESOLVED, (IN_PROGRESS, PENDING)),
    "on: the customer replies": _on_ticket(lambda r: Replies(on(r))),
    "on: reopened": _on_ticket(_reopening),
    "on: its priority raised to high": _on_ticket(lambda r: Reprioritises(raised_to(on(r), "high"))),
    "on: a breach is announced": _on_ticket(lambda r: Escalates(response_of(on(r)))),
    "on: cancelled": _on_ticket(lambda r: Cancels(on(r))),
}

MATRICES = (
    Axes[SlaDesk]("policy", TODAY, POLICY_SCENES, POLICY_ACTIONS, policies_told_apart,
                  state_of=lambda m, p: policies_told_apart(m), entities=lambda m: m.policies),
    Axes[SlaDesk]("ticket clock", TODAY, CLOCK_SCENES, CLOCK_ACTIONS, clock_told_apart, state_of=clock_scene,
                  entities=lambda m: m.tickets),
)
