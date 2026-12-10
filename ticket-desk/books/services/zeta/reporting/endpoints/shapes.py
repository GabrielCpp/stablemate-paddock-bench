"""The messages the reporting service sends and accepts, each declared once, under the proto file's names."""

from __future__ import annotations

from typing import Any

from ostler.book import Answer, Code, Enum, Field, Id, Int, List, Map, Num, Object, STATUS, Str, in_order, no_repeat

from ..model.records import KINDS, Agent, ReportResult, ScheduledReport, Team

STAMP = Str(format="date-time")
CLOCK = "the service fills a bound left out from its own clock, which the book cannot set"
SHARED_DESK = ("every ticket of the shared environment in the window is counted, whoever opened it; the journeys "
               "check a window from before the desk opened counts nothing and that the breakdowns add up to the total")

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "no bearer token was sent")
NOT_STAFF = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a customer; reports are for IT staff")
NOT_ADMIN = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not an admin: only an admin manages reports")
BAD_KIND = "the kind is not queue, workload or sla"
CRON_SAMPLES = {"a list of minutes": "0,30 6 1 1 *", "a range of hours": "0 6-8 1 1 *", "a step of weekdays": "0 6 1 1 */2"}


def holds_active_work(entries: list[Any]) -> list[str]:
    """every agent listed holds at least one active ticket"""
    return [f"{row.get('agent_id')} holds none" for row in entries if int(row.get("open", 0)) + int(row.get("in_progress", 0)) < 1]


PERIOD_IN = Object(
    "Period",
    **{
        "from": Field(STAMP, required=False, does="left out, thirty days before the end of the window"),
        "to": Field(STAMP, required=False, does="left out, the service's now"),
    },
)

PERIOD = Object(
    "Period",
    **{
        "from": Field(STAMP, opaque=CLOCK, does="the start sent, else thirty days before the end"),
        "to": Field(STAMP, opaque=CLOCK, does="the end sent, else the moment the report was read"),
    },
)

QUEUE_ASK = Object("GetQueueReportRequest",
                   period=Field(PERIOD_IN, required=False, does="the window tickets were opened in; left out, the last thirty days"))

SLA_ASK = Object(
    "GetSlaReportRequest",
    period=Field(PERIOD_IN, required=False, does="the window timers stopped in; left out, the last thirty days"),
    team_id=Field(Id(Team, Str(), strangers="a team id is the name an admin gave the team; the book reads it as written"),
                  required=False, does="a filter; left out every team, and a team nobody runs lists nothing"),
)

QUEUE_REPORT = Object(
    "QueueReport",
    period=Field(PERIOD),
    total=Field(Int(), opaque=SHARED_DESK, does="tickets opened in the window"),
    by_status=Field(Map(Int()), opaque=SHARED_DESK, does="the same tickets counted by status, lower case"),
    by_category=Field(Map(Int()), opaque=SHARED_DESK, does="counted by category, lower case"),
    by_priority=Field(Map(Int()), opaque=SHARED_DESK, does="counted by priority, lower case"),
    by_team=Field(Map(Int()), opaque=SHARED_DESK, does="counted by team id; a ticket with no team counts under unassigned"),
)

AGENT_LOAD = Object(
    "AgentLoad",
    agent_id=Field(Id(Agent, Str()), does="the sub of an agent who holds at least one active ticket"),
    agent_name=Field(Str(), does="the name the user service lists for that agent, empty for a sub it does not list as an agent"),
    open=Field(Int(), does="active tickets not in progress: open, triaged or pending the customer"),
    in_progress=Field(Int()),
    median_age_seconds=Field(Int(), does="the median age of the agent's active tickets, read on the service's clock"),
)

WORKLOAD_REPORT = Object(
    "WorkloadReport",
    agents=Field(List(AGENT_LOAD, entries=(no_repeat("agent_id"), in_order("agent_id"), holds_active_work)),
                 does="one row per assignee of an active ticket, by agent id"),
)

TEAM_SLA = Object(
    "TeamSla",
    team_id=Field(Id(Team, Str()), does="the team whose timers stopped in the window, or unassigned"),
    response_met=Field(Int()),
    response_breached=Field(Int()),
    resolution_met=Field(Int()),
    resolution_breached=Field(Int()),
    avg_response_minutes=Field(Num()),
    avg_resolution_minutes=Field(Num()),
)

SLA_REPORT = Object("SlaReport", period=Field(PERIOD),
                    teams=Field(List(TEAM_SLA, entries=(no_repeat("team_id"),)), does="one row per team"))

SCHEDULE = Object(
    "ScheduledReport",
    id=Field(Id(ScheduledReport, Str()), does="issued by the service, SC- and a number"),
    kind=Field(Str()),
    cron=Field(Str(), does="as sent, read in UTC"),
    recipients=Field(List(Str()), does="as sent, in the order sent"),
    created_by=Field(Str(), does="the admin who made it"),
    last_run_at=Field(STAMP, nullable=True, opaque="stamped by the scheduler's clock when it fires the schedule",
                      does="when the scheduler last fired it; null until it first fires"),
    created_at=Field(STAMP, opaque="stamped by the service's clock"),
)

SCHEDULE_IN = Object(
    "CreateScheduledReportRequest",
    kind=Field(Enum(KINDS), does="queue, workload or sla"),
    cron=Field(Str(classes=CRON_SAMPLES), does="five fields: minute hour day month weekday, in UTC"),
    recipients=Field(List(Str()), required=False, does="the subs told when it fires; left out, nobody"),
)

SCHEDULE_ID = Object("DeleteScheduledReportRequest", id=Field(Id(ScheduledReport, Str()), does="the schedule's id"))

SCHEDULES = Object("ListScheduledReportsResponse", reports=Field(List(SCHEDULE), does="every schedule, oldest first"))

RUN_IN = Object(
    "RunReportRequest",
    kind=Field(Enum(KINDS), does="queue, workload or sla"),
    recipients=Field(List(Str()), required=False, does="the subs told it is ready; left out, the admin who ran it"),
)

RESULT = Object(
    "ReportResult",
    id=Field(Id(ReportResult, Str()), does="issued by the service, RR- and a number"),
    schedule_id=Field(Id(ScheduledReport, Str(), strangers="a run carries the word adhoc where a fired schedule carries its id"),
                      does="adhoc for a run"),
    kind=Field(Str()),
    payload_json=Field(Str(), opaque="the report counts what the shared environment holds over the last thirty days",
                       does="the report as JSON, the same report the matching read gives with no window"),
    created_at=Field(STAMP, opaque="stamped by the service's clock"),
)
