"""The admin's calls: schedule a report, list the schedules, drop one, and produce a report now."""

from ostler.book import Answer, Bearer, Code, Rpc, STATUS

from ..model import actions
from .reports import RPC, SERVER, SERVICE, WIRING
from .shapes import BAD_KIND, NOT_ADMIN, NOT_SIGNED_IN, RESULT, RUN_IN, SCHEDULE, SCHEDULE_ID, SCHEDULE_IN, SCHEDULES

STORE = "reporting/store/store.go::"
DOMAIN = "reporting/domain/report.go::"


class ListScheduledReports(Rpc):
    rpc = RPC + "ListScheduledReports"
    host = "reporting"
    auth = (Bearer(),)
    answers = (Answer(Code.OK, SCHEDULES, "every schedule, oldest first"), NOT_ADMIN, NOT_SIGNED_IN)
    source = (SERVER + "Server.ListScheduledReports", SERVER + "scheduleProto", SERVICE + "Service.Schedules",
              STORE + "Store.Schedules", *WIRING)
    does = "Lists every scheduled report, whoever made it, oldest first."
    carries = actions.ListSchedules


class CreateScheduledReport(Rpc):
    rpc = RPC + "CreateScheduledReport"
    host = "reporting"
    auth = (Bearer(),)
    body = SCHEDULE_IN
    answers = (
        Answer(Code.OK, SCHEDULE, "the schedule as kept, with its id, never fired yet", creates="id"),
        Answer(Code.INVALID_ARGUMENT, STATUS, BAD_KIND + ", or the cron is not five fields of digits, *, / and -"),
        NOT_ADMIN,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.CreateScheduledReport", SERVER + "scheduleProto", SERVICE + "Service.CreateSchedule",
              DOMAIN + "ValidKind", DOMAIN + "ValidCron", STORE + "Store.NextID", STORE + "Store.CreateSchedule",
              STORE + "Store.Schedule", *WIRING)
    does = ("Schedules a report on a cron read in UTC. The scheduler fires it on the first minute that matches after it "
            "was made or last fired, produces the report and tells its recipients.")
    carries = actions.CreateSchedule


class DeleteScheduledReport(Rpc):
    rpc = RPC + "DeleteScheduledReport"
    host = "reporting"
    auth = (Bearer(),)
    body = SCHEDULE_ID
    answers = (
        Answer(Code.OK, None, "the schedule is gone and never fires again"),
        Answer(Code.NOT_FOUND, STATUS, "no schedule has this id"),
        NOT_ADMIN,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.DeleteScheduledReport", SERVICE + "Service.DeleteSchedule", STORE + "Store.Schedule",
              STORE + "Store.DeleteSchedule", *WIRING)
    does = "Drops a schedule. The results it already produced stay in the store."
    carries = actions.DeleteSchedule


class RunReport(Rpc):
    rpc = RPC + "RunReport"
    host = "reporting"
    auth = (Bearer(),)
    body = RUN_IN
    answers = (
        Answer(Code.OK, RESULT, "the report produced now, as JSON, under the schedule id adhoc", creates="id"),
        Answer(Code.INVALID_ARGUMENT, STATUS, BAD_KIND),
        NOT_ADMIN,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.RunReport", SERVICE + "Service.Run", SERVICE + "Service.produce", SERVICE + "Service.payload",
              STORE + "Store.NextID", STORE + "Store.PutResult", *WIRING)
    does = ("Produces a report of the last thirty days now, keeps it and tells its recipients it is ready; with no "
            "recipients, the admin who ran it.")
    carries = actions.RunReport


ALL = (ListScheduledReports, CreateScheduledReport, DeleteScheduledReport, RunReport)
