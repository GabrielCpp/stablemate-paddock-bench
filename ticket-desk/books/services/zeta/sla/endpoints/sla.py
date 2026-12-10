"""The calls of `sla.v1.SlaService`, one `Rpc` each. Every call carries a bearer token, and the user service says
who the caller is; the service's own `serve` command starts the server that answers them."""

from ostler.book import Answer, Bearer, Code, Rpc, STATUS

from ..model import actions
from .shapes import (ADMIN_ONLY, AT_RISK_LIST, AT_RISK_QUERY, ATTAINMENT, ATTAINMENT_QUERY, DELETE, NAMED, NO_POLICY,
                     NOT_SIGNED_IN, POLICIES, POLICY, READ_CLOCK, STAFF_ONLY, TICKET_SLA, UPSERT)

SERVICE = "sla.v1.SlaService/"
SERVER = "sla/server/server.go::"
WIRING = ("sla/app/commands.go::NewRootCmd", "sla/app/container.go::NewContainer",
          "sla/app/container.go::Container.ServeRunner", SERVER + "New", SERVER + "Server.Register")
CLOCK = (SERVER + "Server.ticketToProto", SERVER + "Server.timerToProto", "sla/service/service.go::Service.Calendar")


class ListPolicies(Rpc):
    rpc = SERVICE + "ListPolicies"
    host = "sla"
    auth = (Bearer(),)
    answers = (Answer(Code.OK, POLICIES, "every policy"), STAFF_ONLY, NOT_SIGNED_IN)
    does = "Lists every policy, in the order of category and priority. Staff only."
    source = (SERVER + "Server.ListPolicies", SERVER + "policyToProto", *WIRING)
    carries = actions.ReadPolicies


class GetPolicy(Rpc):
    rpc = SERVICE + "GetPolicy"
    host = "sla"
    auth = (Bearer(),)
    body = NAMED
    answers = (Answer(Code.OK, POLICY, "the policy"), STAFF_ONLY, NO_POLICY, NOT_SIGNED_IN)
    does = "Reads the policy of one category and priority. Staff only."
    source = (SERVER + "Server.GetPolicy", SERVER + "policyToProto", *WIRING)
    carries = actions.ReadPolicy


class UpsertPolicy(Rpc):
    rpc = SERVICE + "UpsertPolicy"
    host = "sla"
    auth = (Bearer(),)
    body = UPSERT
    answers = (
        Answer(Code.OK, POLICY, "the policy as now stored"),
        ADMIN_ONLY,
        Answer(Code.INVALID_ARGUMENT, STATUS,
               "the category or priority is not one the ticket service knows, or the minutes are out of order"),
        NOT_SIGNED_IN,
    )
    does = ("Writes the targets of one category and priority, as a new policy or over the old one. Admins only. A "
            "flag left out is off. Tickets already open keep their targets until their category or priority changes.")
    source = (SERVER + "Server.UpsertPolicy", SERVER + "policyToProto", *WIRING)
    carries = actions.WritePolicy


class DeletePolicy(Rpc):
    rpc = SERVICE + "DeletePolicy"
    host = "sla"
    auth = (Bearer(),)
    body = DELETE
    answers = (Answer(Code.OK, None, "the policy is gone"), ADMIN_ONLY, NO_POLICY, NOT_SIGNED_IN)
    does = ("Removes the policy of one category and priority. Admins only. A ticket of that pair opened later falls "
            "back on another policy of its priority, or on 480 and 2400 minutes.")
    source = (SERVER + "Server.DeletePolicy", *WIRING)
    carries = actions.RemovePolicy


class GetTicketSla(Rpc):
    rpc = SERVICE + "GetTicketSla"
    host = "sla"
    auth = (Bearer(),)
    body = READ_CLOCK
    answers = (
        Answer(Code.OK, TICKET_SLA, "both timers of the ticket"),
        Answer(Code.NOT_FOUND, STATUS, "the service never heard of the ticket, or a customer names a ticket the "
                                       "ticket service does not know"),
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer names a ticket that is not theirs"),
        NOT_SIGNED_IN,
    )
    does = ("Reads the response and resolution timers of one ticket. Staff read any ticket; a customer's call goes "
            "through the ticket service, which lets them read only their own.")
    source = (SERVER + "Server.GetTicketSla", *CLOCK, *WIRING)
    carries = actions.ReadClock


class ListAtRisk(Rpc):
    rpc = SERVICE + "ListAtRisk"
    host = "sla"
    auth = (Bearer(),)
    body = AT_RISK_QUERY
    answers = (Answer(Code.OK, AT_RISK_LIST, "the running timers due within the window"), STAFF_ONLY, NOT_SIGNED_IN)
    does = ("Lists the running timers with no more business minutes left than the window, an hour when none is given, "
            "soonest due first, within one team or across the desk. A paused or stopped timer is never at risk. Staff only.")
    source = (SERVER + "Server.ListAtRisk", *CLOCK, *WIRING)
    carries = actions.ListTimersAtRisk


class GetAttainment(Rpc):
    rpc = SERVICE + "GetAttainment"
    host = "sla"
    auth = (Bearer(),)
    body = ATTAINMENT_QUERY
    answers = (Answer(Code.OK, ATTAINMENT, "one row per team with a timer that stopped within the window"), STAFF_ONLY,
               NOT_SIGNED_IN)
    does = ("Counts, per team, the timers that stopped within a window and whether each met its target. The window "
            "is the last day, week or month, or the bounds given. A ticket in no team counts under unassigned. Staff only.")
    source = (SERVER + "Server.GetAttainment", SERVER + "optional", *WIRING)
    carries = actions.ReadAttainment


ALL = (ListPolicies, GetPolicy, UpsertPolicy, DeletePolicy, GetTicketSla, ListAtRisk, GetAttainment)
