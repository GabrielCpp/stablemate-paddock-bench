"""Every message the SLA service reads and answers, named as `proto/sla/v1/sla.proto` names it."""

from ostler.book import Answer, Bool, Code, Field, Id, Int, List, Num, Object, STATUS, Str

from ..model.records import Team, TicketSlaRecord

THE_CLOCK = "the service reads it off the instant the ticket opened and the business hours since, which the book cannot know"
NOW = "the service counts it from its own clock"
OUR_TEAM = "a list filters on the team, so a team only one play hands tickets to lists only that play's tickets"
A_TICKET = "the id the ticket service issued when the play opened the ticket"

POLICY = Object(
    "Policy",
    category=Field(Str(), does="hardware, software, access, network or other"),
    priority=Field(Str(), does="low, normal, high or critical"),
    first_response_minutes=Field(Int(), does="business minutes until the first response is due"),
    resolution_minutes=Field(Int(), does="business minutes until the ticket must be solved"),
    notify_team_lead=Field(Bool(), does="the team lead hears of a breach"),
    raise_priority=Field(Bool(), does="a breach raises the ticket's priority one step"),
)

POLICIES = Object("ListPoliciesResponse", policies=Field(List(POLICY), does="in the order of category, then priority"))

TIMER = Object(
    "TimerState",
    due=Field(Str(format="date-time"), opaque=THE_CLOCK,
              does="the moment the target runs out, counting business hours only (08:00 to 18:00, Monday to Friday, Paris)"),
    remaining_minutes=Field(Int(), opaque=NOW, does="business minutes left; below zero once due"),
    target_minutes=Field(Int(), does="the policy's target the ticket is held to"),
    running=Field(Bool(), does="the timer counts now"),
    stopped=Field(Bool(), does="the timer will not count again unless the ticket is reopened"),
    warned=Field(Bool(), does="four fifths of the target went by while it ran"),
    breached=Field(Bool(), does="the due time went by while it ran"),
    stopped_at=Field(Str(format="date-time"), nullable=True, opaque=NOW, does="set exactly when the timer stopped"),
)

TICKET_SLA = Object(
    "TicketSla",
    ticket_id=Field(Id(TicketSlaRecord, Str()), does=A_TICKET),
    team_id=Field(Id(Team, Str(), minted=OUR_TEAM), does="the team the ticket was last handed to; empty before"),
    paused=Field(Bool(), does="the resolution timer waits, neither running nor stopped: the ticket waits on its customer"),
    response=Field(TIMER, does="the first-response timer"),
    resolution=Field(TIMER, does="the resolution timer"),
)

AT_RISK = Object(
    "AtRiskTicket",
    sla=Field(TICKET_SLA, does="both timers of the ticket"),
    timer=Field(Str(), does="which timer is close: response or resolution"),
    due=Field(Str(format="date-time"), opaque=THE_CLOCK),
    remaining_minutes=Field(Int(), opaque=NOW),
)

AT_RISK_LIST = Object("ListAtRiskResponse",
                      tickets=Field(List(AT_RISK), does="one entry per running timer within the window, soonest due first"))

TEAM_ATTAINMENT = Object(
    "TeamAttainment",
    team_id=Field(Id(Team, Str(), minted=OUR_TEAM), does="the team, or unassigned for tickets in none"),
    period=Field(Str(), does="day, week or month as asked, custom when a bound was given"),
    response_met=Field(Int()),
    response_breached=Field(Int()),
    resolution_met=Field(Int()),
    resolution_breached=Field(Int()),
    avg_response_minutes=Field(Num(), opaque="business minutes each ticket waited, which the clock counts"),
    avg_resolution_minutes=Field(Num(), opaque="business minutes each ticket took, which the clock counts"),
)

ATTAINMENT = Object("GetAttainmentResponse", teams=Field(List(TEAM_ATTAINMENT), does="one row per team, in the order of the team ids"))

CATEGORY = Field(Str(classes={"a word no ticket has": "printers", "in capitals": "HARDWARE"}),
                 does="the policy's category, as stored in lower case; any other word names no policy")
PRIORITY = Field(Str(classes={"a word no ticket has": "urgent", "in capitals": "NORMAL"}),
                 does="the policy's priority, as stored in lower case; any other word names no policy")

NAMED = Object("GetPolicyRequest", category=CATEGORY, priority=PRIORITY)
DELETE = Object("DeletePolicyRequest", category=CATEGORY, priority=PRIORITY)

UPSERT = Object(
    "UpsertPolicyRequest",
    policy=Field(Object(
        "Policy",
        category=Field(Str(), does="one of the five categories, in lower case"),
        priority=Field(Str(), does="one of the four priorities, in lower case"),
        first_response_minutes=Field(Int(), does="above 0"),
        resolution_minutes=Field(Int(), does="at least the first response"),
        notify_team_lead=Field(Bool(), required=False, does="left out, off"),
        raise_priority=Field(Bool(), required=False, does="left out, off"),
    ), does="the whole policy, written over any policy of the same category and priority"),
)

READ_CLOCK = Object("GetTicketSlaRequest", ticket_id=Field(Id(TicketSlaRecord, Str()), does=A_TICKET))

AT_RISK_QUERY = Object(
    "ListAtRiskRequest",
    within_minutes=Field(Int(), required=False, does="business minutes; left out or not above 0, 60"),
    team_id=Field(Id(Team, Str(), minted=OUR_TEAM), required=False, does="left out, every team"),
)

ATTAINMENT_QUERY = Object(
    "GetAttainmentRequest",
    team_id=Field(Id(Team, Str(), minted=OUR_TEAM), required=False, does="left out, every team"),
    period=Field(Str(classes={"day": "day", "week": "week", "month": "month", "a word the service does not know": "year"}),
                 required=False, does="day or month; any other word, or none, is a week back from now"),
    to=Field(Str(format="date-time"), required=False, does="the window's end; left out, now"),
    **{"from": Field(Str(format="date-time"), required=False, does="the window's start; left out, the period's start")},
)

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "the call carries no bearer token")
STAFF_ONLY = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a customer, and the call is for agents")
ADMIN_ONLY = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not an admin")
NO_POLICY = Answer(Code.NOT_FOUND, STATUS, "no policy has this category and priority")
