"""The three reads: the queue, the agents' workload and the SLA attainment. Each is computed when asked, from the
ticket, user and SLA services, which the reporting service calls with the caller's own token."""

from ostler.book import Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import NOT_SIGNED_IN, NOT_STAFF, QUEUE_ASK, QUEUE_REPORT, SLA_ASK, SLA_REPORT, WORKLOAD_REPORT

SERVER = "reporting/server/server.go::"
SERVICE = "reporting/service/service.go::"
SOURCE = "reporting/app/source.go::"
RPC = "reporting.v1.ReportingService/"
WIRING = ("reporting/app/commands.go::NewRootCmd", "reporting/app/container.go::NewContainer",
          "reporting/app/container.go::Container.ServeRunner", SERVER + "New", SERVER + "Server.Register",
          SERVICE + "New", SERVICE + "Service.caller")


class GetQueueReport(Rpc):
    rpc = RPC + "GetQueueReport"
    host = "reporting"
    auth = (Bearer(),)
    body = QUEUE_ASK
    answers = (Answer(Code.OK, QUEUE_REPORT, "the tickets opened in the window, counted four ways"), NOT_STAFF, NOT_SIGNED_IN)
    source = (SERVER + "Server.GetQueueReport", SERVER + "bounds", SERVER + "periodProto", SERVER + "counts",
              SERVICE + "Service.Queue", SERVICE + "Service.queue", SERVICE + "Service.period", SOURCE + "source.Created",
              SOURCE + "source.list", SOURCE + "rowOf", SOURCE + "enumName", "reporting/domain/report.go::BuildQueue",
              *WIRING)
    does = ("Counts the tickets opened in a window by status, category, priority and team. The window ends now and starts "
            "thirty days before its end unless the caller bounds it; a start after the end counts nothing.")
    carries = actions.ReadQueue


class GetAgentWorkload(Rpc):
    rpc = RPC + "GetAgentWorkload"
    host = "reporting"
    auth = (Bearer(),)
    answers = (Answer(Code.OK, WORKLOAD_REPORT, "one row per assignee of an active ticket"), NOT_STAFF, NOT_SIGNED_IN)
    source = (SERVER + "Server.GetAgentWorkload", SERVICE + "Service.Workload", SERVICE + "Service.workload",
              SOURCE + "source.Active", SOURCE + "source.AgentNames", SOURCE + "source.list", SOURCE + "rowOf",
              SOURCE + "enumName", "reporting/domain/report.go::BuildWorkload", *WIRING)
    does = ("Lists, for each person holding an active ticket, how many are in progress, how many wait in another active "
            "status and the median age of them all. The name is the user service's agent name, empty for anyone else.")
    carries = actions.ReadWorkload


class GetSlaReport(Rpc):
    rpc = RPC + "GetSlaReport"
    host = "reporting"
    auth = (Bearer(),)
    body = SLA_ASK
    answers = (Answer(Code.OK, SLA_REPORT, "per team, the response and resolution timers met and breached in the window"),
               NOT_STAFF, NOT_SIGNED_IN)
    source = (SERVER + "Server.GetSlaReport", SERVER + "bounds", SERVER + "periodProto", SERVICE + "Service.Sla",
              SERVICE + "Service.sla", SERVICE + "Service.period", SOURCE + "source.Attainment", *WIRING)
    does = ("Reads the SLA service's attainment for the timers that stopped in a window, every team or the one named. The "
            "window defaults as the queue report's does.")
    carries = actions.ReadSla


ALL = (GetQueueReport, GetAgentWorkload, GetSlaReport)
