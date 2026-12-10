"""What the reporting service keeps, and what it shows. A schedule and a result are rows of its own table. A report
is read off the ticket, user and SLA services at the moment it is asked for, so the model keeps none: it holds only
what a caller can predict of one."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

KINDS = ("queue", "workload", "sla")
ADHOC = "adhoc"
FIRED = "fired by the scheduler"


@dataclass(frozen=True)
class ScheduledReport:
    """A report an admin asked for on a cron: its kind, when it fires and who hears of it. `last_run_at` is set once
    the scheduler has fired it."""

    id: str
    kind: str
    cron: str
    recipients: tuple[str, ...]
    created_by: str
    last_run_at: str | None = None

    source: ClassVar[tuple[str, ...]] = (
        "reporting/domain/report.go::Schedule",
        "reporting/domain/report.go::Schedule.Reindex",
        "reporting/domain/report.go::SchedulePK",
        "reporting/store/store.go::Spec",
        "reporting/store/store.go::New",
        "reporting/store/store.go::Store.CreateSchedule",
        "reporting/store/store.go::Store.Schedule",
        "reporting/store/store.go::Store.Schedules",
        "reporting/store/store.go::Store.MarkRun",
        "reporting/service/service.go::Service.RunDue",
        "reporting/handlers/scheduler.go::NewScheduler",
        "reporting/handlers/scheduler.go::Scheduler.Run",
        "reporting/app/container.go::Container.SchedulerRunner",
        "reporting/app/commands.go::NewRootCmd",
    )

    def __str__(self) -> str:
        return f"{self.kind} report at {self.cron!r} [{self.id[:8]}]"


@dataclass(frozen=True)
class ReportResult:
    """One produced report: the JSON of the report as it stood, under the schedule that fired it or `adhoc`."""

    id: str
    schedule_id: str
    kind: str

    source: ClassVar[tuple[str, ...]] = (
        "reporting/domain/report.go::Result",
        "reporting/domain/report.go::Result.Reindex",
        "reporting/domain/report.go::ResultSK",
        "reporting/store/store.go::Store.NextID",
        "reporting/store/store.go::Store.PutResult",
        "reporting/store/store.go::Store.Results",
        "reporting/app/commands.go::NewRootCmd",
    )

    def __str__(self) -> str:
        return f"{self.kind} result for {self.schedule_id} [{self.id[:8]}]"


class Agent:
    """An agent of the user service, as a workload row names one."""


class Team:
    """A team of the SLA service, as an attainment row names one."""


@dataclass(frozen=True)
class Period:
    """The window a report covers, as the caller sent it."""

    from_: str | None
    to: str | None


@dataclass(frozen=True)
class QueueReport:
    period: Period


@dataclass(frozen=True)
class WorkloadReport:
    agents: tuple[object, ...] = ()


@dataclass(frozen=True)
class SlaReport:
    period: Period
    teams: tuple[object, ...] = ()


@dataclass(frozen=True)
class ScheduleList:
    reports: tuple[ScheduledReport, ...]
