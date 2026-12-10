"""The calls that read many tickets: the desk's queue, a customer's own tickets, a search, and the queue's counts."""

from ostler.book import Answer, Code, Rpc, STATUS

from ...shared.answers import NOT_SIGNED_IN
from ..model import actions
from .common import AUTH, CONVERT, HOST, RPC, SERVER
from .shapes import MINE, QUERY, SEARCH, SUMMARY, TICKET_PAGE

AGENTS_ONLY = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff")
BAD_TOKEN = Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service issued")


class ListTickets(Rpc):
    rpc = RPC + "ListTickets"
    host = HOST
    auth = AUTH
    body = QUERY
    answers = (
        Answer(Code.OK, TICKET_PAGE, "one page of the tickets every filter matches, newest change first unless sorted otherwise"),
        BAD_TOKEN,
        AGENTS_ONLY,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.ListTickets", SERVER + "listResponse", CONVERT + "statusFromProto",
              CONVERT + "optionalStatus", CONVERT + "sortFromProto", CONVERT + "ticketsToProto")
    does = ("The desk's queue: every ticket, or those matching each filter sent. A customer, an assignee or a team "
            "filter reads the matching index; the rest scan the table.")
    carries = actions.ListTickets


class ListMyTickets(Rpc):
    rpc = RPC + "ListMyTickets"
    host = HOST
    auth = AUTH
    body = MINE
    answers = (
        Answer(Code.OK, TICKET_PAGE, "one page of the caller's own tickets: unfinished ones first, then newest change first"),
        BAD_TOKEN,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.ListMyTickets",)
    does = "Lists the tickets the caller is the customer of, the ones still being worked first."
    carries = actions.ListMyTickets


class SearchTickets(Rpc):
    rpc = RPC + "SearchTickets"
    host = HOST
    auth = AUTH
    body = SEARCH
    answers = (
        Answer(Code.OK, TICKET_PAGE, "one page of the matches: an id match first, then a title match, then the rest, newest change first among equals"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "no query was sent, or the page token is not one the service issued"),
        AGENTS_ONLY,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.SearchTickets",)
    does = "Finds tickets whose id starts with the query, or whose title, description or a tag holds it, case folded."
    carries = actions.SearchTickets


class GetQueueSummary(Rpc):
    rpc = RPC + "GetQueueSummary"
    host = HOST
    auth = AUTH
    answers = (
        Answer(Code.OK, SUMMARY, "the counts of every ticket by status, category, priority and team, and how long the oldest open one has waited"),
        AGENTS_ONLY,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.GetQueueSummary", SERVER + "counts")
    does = "Counts the whole queue for the desk; a ticket with no team counts under 'unassigned'."
    carries = actions.ReadQueueSummary


ALL = (ListTickets, ListMyTickets, SearchTickets, GetQueueSummary)
