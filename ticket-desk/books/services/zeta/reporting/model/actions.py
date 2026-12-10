"""What the reporting service does. A report read checks its caller is staff and shows what the model can predict of
it; a schedule or a run checks its caller is the admin. The scheduler fires a schedule when its minute goes by,
which no play waits for: see the unseen `last_run_at` in `service.py`."""

from __future__ import annotations

from dataclasses import replace
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Create, Delete, Show, Transaction, Update

from ..events import ReportReady
from ..fixtures import QueueAsk, Run, Schedule, SlaAsk, Window
from . import rules
from .records import ADHOC, FIRED, Period, QueueReport, ReportResult, ScheduleList, ScheduledReport, SlaReport, WorkloadReport
from .state import Reporting

SERVICE = "reporting/service/service.go::"
DOMAIN = "reporting/domain/report.go::"
STORE = "reporting/store/store.go::"


def period_of(window: Window | None) -> Period:
    if window is None:
        return Period(None, None)
    return Period(window.from_, window.to)


class ReadQueue(Action[QueueAsk, Reporting]):
    accept = QueueAsk
    rules = (rules.staff_only,)
    source = (SERVICE + "Service.Queue", SERVICE + "Service.queue", SERVICE + "Service.period", DOMAIN + "BuildQueue")

    @staticmethod
    def reduce(a: QueueAsk, s: Reporting, by: Actor | None) -> Show:
        return Show(QueueReport(period_of(a.period)))


class ReadWorkload(Action[Any, Reporting]):
    rules = (rules.staff_only,)
    source = (SERVICE + "Service.Workload", SERVICE + "Service.workload", DOMAIN + "BuildWorkload")

    @staticmethod
    def reduce(a: Any, s: Reporting, by: Actor | None) -> Show:
        return Show(WorkloadReport())


class ReadSla(Action[SlaAsk, Reporting]):
    accept = SlaAsk
    rules = (rules.staff_only,)
    source = (SERVICE + "Service.Sla", SERVICE + "Service.sla", SERVICE + "Service.period")

    @staticmethod
    def reduce(a: SlaAsk, s: Reporting, by: Actor | None) -> Show:
        return Show(SlaReport(period_of(a.period)))


class ListSchedules(Action[Any, Reporting]):
    rules = (rules.admin_only,)
    source = (SERVICE + "Service.Schedules", STORE + "Store.Schedules")

    @staticmethod
    def reduce(a: Any, s: Reporting, by: Actor | None) -> Show:
        return Show(ScheduleList(tuple(s.schedules)))


class CreateSchedule(Action[Schedule, Reporting]):
    accept = Schedule
    rules = (rules.admin_only, rules.kind_unknown, rules.cron_malformed)
    source = (SERVICE + "Service.CreateSchedule", DOMAIN + "ValidKind", DOMAIN + "ValidCron", STORE + "Store.NextID",
              STORE + "Store.CreateSchedule", STORE + "Store.Schedule")

    @staticmethod
    def reduce(a: Schedule, s: Reporting, by: Actor | None) -> Transaction:
        a.set(id=str(uuid4()))
        assert a.id is not None and by is not None
        kept = ScheduledReport(a.id, a.kind or "", a.cron or "", tuple(a.recipients or ()), by.identity)
        return Transaction(Create(s.schedules, kept))


class DeleteSchedule(Action[Schedule, Reporting]):
    accept = Schedule
    rules = (rules.admin_only, rules.schedule_not_found)
    source = (SERVICE + "Service.DeleteSchedule", STORE + "Store.Schedule", STORE + "Store.DeleteSchedule")

    @staticmethod
    def reduce(a: Schedule, s: Reporting, by: Actor | None) -> Transaction:
        return Transaction(Delete(s.schedules, a.id))


class RunReport(Action[Run, Reporting]):
    accept = Run
    rules = (rules.admin_only, rules.kind_unknown)
    emits = (ReportReady,)
    source = (SERVICE + "Service.Run", SERVICE + "Service.produce", SERVICE + "Service.payload", STORE + "Store.NextID",
              STORE + "Store.PutResult")

    @staticmethod
    def reduce(a: Run, s: Reporting, by: Actor | None) -> Transaction:
        a.set(id=str(uuid4()))
        assert a.id is not None
        return Transaction(Create(s.results, ReportResult(a.id, ADHOC, a.kind or "")))

    @staticmethod
    def announces(event: Any, a: Run, s: Reporting, by: Actor | None) -> dict[str, Any]:
        """The result the run wrote, its kind, and its recipients: the ones sent, else the admin who ran it."""
        recipients = list(a.recipients or ()) or ([by.identity] if by is not None else [])
        return {"report_id": a.id, "kind": a.kind, "recipients": recipients}


class FireSchedule(Action[Schedule, Reporting]):
    """The scheduler finds a schedule whose cron minute went by since it was made or last fired. It marks the
    schedule run, produces the report of the last thirty days under the schedule's id and tells its recipients."""

    accept = Schedule
    clock = "the first minute the schedule's cron names goes by after it was made or last fired"
    emits = (ReportReady,)
    source = (SERVICE + "Service.RunDue", SERVICE + "Service.produce", SERVICE + "Service.payload", DOMAIN + "Due",
              DOMAIN + "CronMatches", DOMAIN + "fieldMatches", DOMAIN + "atoi", STORE + "Store.MarkRun",
              STORE + "Store.NextID", STORE + "Store.PutResult", "reporting/handlers/scheduler.go::NewScheduler",
              "reporting/handlers/scheduler.go::Scheduler.Run", "reporting/app/container.go::Container.SchedulerRunner")

    @staticmethod
    def reduce(a: Schedule, s: Reporting, by: Actor | None) -> Transaction:
        kept = s.schedules[a.id]
        return Transaction(Update(s.schedules, a.id, replace(kept, last_run_at=FIRED)),
                           Create(s.results, ReportResult(str(uuid4()), kept.id, kept.kind)))

    @staticmethod
    def announces(event: Any, a: Schedule, s: Reporting, by: Actor | None) -> dict[str, Any]:
        """The schedule's kind; the result's id is one no answer shows the book."""
        return {"kind": s.schedules[a.id].kind}
