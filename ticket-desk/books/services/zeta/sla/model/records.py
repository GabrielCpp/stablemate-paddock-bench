"""What the SLA service keeps: one policy per category and priority, which says how many business minutes a ticket
has for its first response and for its resolution, and two timers per ticket, one for each of those targets.

A reader tells a ticket's clock apart by its timers: a timer runs, waits (neither running nor stopped) or has
stopped, and it may have been warned or have breached. A ticket is paused while its resolution timer waits."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

CATEGORIES = ("hardware", "software", "access", "network", "other")
PRIORITIES = ("low", "normal", "high", "critical")
DEFAULT_FIRST = 480
DEFAULT_SOLVE = 2400

RESPONSE = "response"
RESOLUTION = "resolution"

SET_BY_THE_CLOCK = "1970-01-01T00:00:00Z"
"""A time the service reads off its own clock or off the ticket's opening instant, which the book cannot know."""

OPEN = "open"
TRIAGED = "triaged"
IN_PROGRESS = "in_progress"
PENDING = "pending_customer"
RESOLVED = "resolved"
CLOSED = "closed"
CANCELLED = "cancelled"
FINAL = (RESOLVED, CLOSED, CANCELLED)


@dataclass(frozen=True)
class PolicyRecord:
    """The targets of one category and priority. `key` is `category#priority`, the order the service lists and
    resolves policies in."""

    source: ClassVar[tuple[str, ...]] = (
        "sla/domain/timer.go::Policy",
        "sla/domain/timer.go::PolicyPK",
        "sla/domain/timer.go::NewPolicy",
        "sla/app/seed.go::Container.Seed",
        "sla/store/store.go::PoliciesSpec",
        "sla/store/store.go::Store.Policies",
        "sla/store/store.go::Store.Policy",
        "sla/store/store.go::Store.PutPolicy",
        "sla/store/store.go::Store.DeletePolicy",
    )

    key: str
    category: str
    priority: str
    first_response_minutes: int
    resolution_minutes: int
    notify_team_lead: bool
    raise_priority: bool


def policy_key(category: str, priority: str) -> str:
    return f"{category}#{priority}"


SEEDED_POLICIES = (
    PolicyRecord(policy_key("hardware", "normal"), "hardware", "normal", 120, 960, True, True),
    PolicyRecord(policy_key("software", "normal"), "software", "normal", 120, 960, True, True),
    PolicyRecord(policy_key("access", "high"), "access", "high", 30, 240, True, True),
    PolicyRecord(policy_key("network", "critical"), "network", "critical", 15, 120, True, True),
    PolicyRecord(policy_key("other", "low"), "other", "low", 480, 2400, True, True),
)
"""The policies `sla seed` writes from the shared seed data, each with a team lead told and the priority raised on a
breach."""


@dataclass(frozen=True)
class TimerState:
    """One timer of a ticket, as the service answers it. `due` and `remaining_minutes` move with the clock and with
    the instant the ticket opened, so the book keeps neither; `stopped_at` is set exactly when the timer stopped."""

    kind: str
    target_minutes: int
    running: bool
    stopped: bool
    warned: bool = False
    breached: bool = False
    due: str = SET_BY_THE_CLOCK
    remaining_minutes: int = 0
    stopped_at: str | None = None

    @property
    def active(self) -> bool:
        return self.running and not self.stopped

    @property
    def missed(self) -> bool:
        return self.breached


@dataclass(frozen=True)
class TicketSlaRecord:
    """The two timers of one ticket. `ticket_id` is the id the ticket service issued, which the SLA service files
    the timers under. `team_id` is the team the ticket was last handed to, empty until someone hands it to one.

    `customer`, `category`, `priority` and `status` are what the ticket service last said of the ticket. The SLA
    service reads them from each event it hears and from the ticket service, and the model keeps them to know which
    policy applies and who may read the timers. `escalated` is the mark the service leaves the first time a breach
    raised the ticket's priority."""

    source: ClassVar[tuple[str, ...]] = (
        "sla/domain/timer.go::Timer",
        "sla/domain/timer.go::Kind",
        "sla/domain/timer.go::Kinds",
        "sla/domain/timer.go::TicketPK",
        "sla/domain/timer.go::TimerSK",
        "sla/domain/timer.go::NewTimer",
        "sla/domain/timer.go::Timer.Schedule",
        "sla/domain/timer.go::Timer.Active",
        "sla/domain/timer.go::Timer.Consumed",
        "sla/domain/timer.go::Timer.Remaining",
        "sla/domain/calendar.go::Calendar",
        "sla/domain/calendar.go::NewCalendar",
        "sla/domain/calendar.go::parseClock",
        "sla/domain/calendar.go::Calendar.DayMinutes",
        "sla/domain/calendar.go::Calendar.working",
        "sla/domain/calendar.go::Calendar.at",
        "sla/domain/calendar.go::Calendar.nextOpening",
        "sla/domain/calendar.go::Calendar.AddBusinessMinutes",
        "sla/domain/calendar.go::Calendar.BusinessMinutesBetween",
        "sla/app/seed.go::Container.seedTimers",
        "sla/store/store.go::TimersSpec",
        "sla/store/store.go::Escalation",
        "sla/store/store.go::Store",
        "sla/store/store.go::New",
        "sla/store/store.go::Store.Timers",
        "sla/store/store.go::Store.Timer",
        "sla/store/store.go::Store.CreateTimer",
        "sla/store/store.go::Store.SaveTimer",
        "sla/store/store.go::Store.AllTimers",
        "sla/store/store.go::Store.ActiveTimers",
        "sla/store/store.go::Store.MarkEscalated",
    )

    ticket_id: str
    team_id: str
    response: TimerState
    resolution: TimerState
    customer: str
    category: str
    priority: str
    status: str
    escalated: bool = False
    opened: int = 0

    @property
    def paused(self) -> bool:
        return not self.resolution.running and not self.resolution.stopped

    def timer(self, kind: str) -> TimerState:
        return self.response if kind == RESPONSE else self.resolution

    def timers(self) -> tuple[TimerState, TimerState]:
        return (self.response, self.resolution)


@dataclass(frozen=True)
class PolicyList:
    """Every policy, in the order of `category#priority`."""

    policies: tuple[PolicyRecord, ...]


@dataclass(frozen=True)
class AtRiskEntry:
    """One running timer close to its due time, with both timers of its ticket."""

    sla: TicketSlaRecord
    timer: str
    due: str = SET_BY_THE_CLOCK
    remaining_minutes: int = 0


@dataclass(frozen=True)
class AtRiskList:
    """The running timers within the window, soonest due first."""

    tickets: tuple[AtRiskEntry, ...]


@dataclass(frozen=True)
class TeamAttainment:
    """How many timers of one team stopped within the window, met or missed, and their mean business minutes."""

    team_id: str
    period: str
    response_met: int
    response_breached: int
    resolution_met: int
    resolution_breached: int
    avg_response_minutes: float = 0.0
    avg_resolution_minutes: float = 0.0


@dataclass(frozen=True)
class AttainmentList:
    """One row per team, in the order of the team ids."""

    teams: tuple[TeamAttainment, ...]


class Team:
    """A team a ticket is handed to, named by the id the ticket service stores. The SLA service copies it onto the
    timers and filters on it."""
