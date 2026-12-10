"""The lifecycle matrices: one for a schedule, one for the desk the reports read. A schedule is listed or not; the
desk holds what the other services hold, so it has one scene."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date

from ostler.book import Axes, Impossible, Scene

from ..endpoints import (CreateScheduledReport, DeleteScheduledReport, GetAgentWorkload, GetQueueReport, GetSlaReport,
                         ListScheduledReports, RunReport)
from ..fixtures import Schedule, long_ago, queue, run, sla, unscheduled, with_cron, yearly
from .cast import ADMIN, ALEX, CASEY
from .records import ScheduledReport
from .state import Reporting

TODAY = date(2026, 11, 19)


def schedule_of(model: Reporting) -> ScheduledReport | None:
    return next(iter(model.schedules), None)


def _on_schedule(build: Callable[[Schedule], object]) -> Callable[[Reporting], object]:
    def aim(model: Reporting) -> object:
        kept = schedule_of(model)
        if kept is None:
            return Impossible("no schedule is listed to aim at")
        return build(Schedule.of(kept, recipients=list(kept.recipients)))

    return aim


SCHEDULE_SCENES = (
    Scene("(none)", "the cell made no schedule", lambda today: ()),
    Scene("scheduled", "the admin scheduled the New Year queue report for the leads",
          lambda today: (CreateScheduledReport(yearly("queue"), by=ADMIN),)),
)

SCHEDULE_ACTIONS: dict[str, Callable[[Reporting], object]] = {
    "schedule, by the admin": lambda m: CreateScheduledReport(yearly("sla", hour=7), by=ADMIN),
    "schedule, by an agent": lambda m: CreateScheduledReport(yearly("workload"), by=ALEX),
    "list, by the admin": lambda m: ListScheduledReports(by=ADMIN),
    "list, by an agent": lambda m: ListScheduledReports(by=ALEX),
    "drop, by the admin": _on_schedule(lambda s: DeleteScheduledReport(s, by=ADMIN)),
    "drop, by an agent": _on_schedule(lambda s: DeleteScheduledReport(s, by=ALEX)),
    "drop one nobody made": lambda m: DeleteScheduledReport(unscheduled(), by=ADMIN),
    "schedule a kind nobody defined": lambda m: CreateScheduledReport(yearly("backlog"), by=ADMIN),
    "schedule on a cron of four fields": lambda m: CreateScheduledReport(with_cron("0 6 1 1"), by=ADMIN),
    "list, signed out": lambda m: ListScheduledReports(by=None),
}

DESK_SCENES = (
    Scene("serving", "the desk holds whatever tickets, timers and agents the shared environment holds", lambda today: ()),
)

DESK_ACTIONS: dict[str, Callable[[Reporting], object]] = {
    "read the queue, by an agent": lambda m: GetQueueReport(queue(long_ago()), by=ALEX),
    "read the queue, by a customer": lambda m: GetQueueReport(queue(long_ago()), by=CASEY),
    "read the workload, by an agent": lambda m: GetAgentWorkload(by=ALEX),
    "read the workload, by a customer": lambda m: GetAgentWorkload(by=CASEY),
    "read the SLA, by the admin": lambda m: GetSlaReport(sla(long_ago()), by=ADMIN),
    "read the SLA, by a customer": lambda m: GetSlaReport(sla(long_ago()), by=CASEY),
    "run a report, by the admin": lambda m: RunReport(run("sla"), by=ADMIN),
    "run a report, by an agent": lambda m: RunReport(run("sla"), by=ALEX),
    "run a kind nobody defined": lambda m: RunReport(run("tickets"), by=ADMIN),
    "read the queue, signed out": lambda m: GetQueueReport(queue(long_ago()), by=None),
}

MATRICES = (
    Axes[Reporting]("schedule", TODAY, SCHEDULE_SCENES, SCHEDULE_ACTIONS,
                    lambda m: "scheduled" if len(m.schedules) else "(none)",
                    state_of=lambda m, s: "scheduled", entities=lambda m: m.schedules),
    Axes[Reporting]("desk", TODAY, DESK_SCENES, DESK_ACTIONS, lambda m: "serving", state_of=lambda m, _: "serving"),
)
