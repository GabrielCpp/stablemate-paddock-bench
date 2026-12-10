"""The calls that open a ticket, read it, and move it through its life."""

from ostler.book import Answer, Code, Rpc, STATUS

from ..model import actions
from .common import AUTH, CONVERT, GATE, HOST, RPC, SERVER, TICKET_REFUSED
from .shapes import ASSIGN, BY_TICKET, CANCEL, EDIT, MOVE, OPEN_TICKET, TICKET, TICKET_READ

from ...shared.answers import NOT_SIGNED_IN


class CreateTicket(Rpc):
    rpc = RPC + "CreateTicket"
    host = HOST
    auth = AUTH
    body = OPEN_TICKET
    answers = (
        Answer(Code.OK, TICKET, "the ticket, open, with the id the service gave it", creates="id"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the title is blank or too long, the description too long, or no category was chosen"),
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer chose a high or critical priority, or opened a ticket for someone else"),
        Answer(Code.NOT_FOUND, STATUS, "the customer it is opened for, or an asset it names, does not exist"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.CreateTicket", CONVERT + "categoryFromProto", CONVERT + "priorityFromProto",
              CONVERT + "ticketToProto", CONVERT + "slaToProto", CONVERT + "stamp", *GATE)
    does = ("Opens a ticket for the caller, or for a customer when an agent names one. It starts open; an agent who opens a "
            "critical ticket for a customer starts it in progress, assigned to themself and their team.")
    carries = actions.CreateTicket


class GetTicket(Rpc):
    rpc = RPC + "GetTicket"
    host = HOST
    auth = AUTH
    body = BY_TICKET
    answers = (
        Answer(Code.OK, TICKET_READ, "the ticket with its customer, assignee and watchers named"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff, the customer, the assignee or a watcher"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.GetTicket", SERVER + "Server.party", CONVERT + "ticketToProto")
    does = "Reads one ticket, naming each person on it by the name the user service gives."
    carries = actions.GetTicket


class UpdateTicket(Rpc):
    rpc = RPC + "UpdateTicket"
    host = HOST
    auth = AUTH
    body = EDIT
    answers = (
        Answer(Code.OK, TICKET, "the ticket with the fields written"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the mask names no field or one an edit cannot write, or a field written is blank or too long"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.UpdateTicket", SERVER + "ticketResult", CONVERT + "categoryFromProto", CONVERT + "priorityFromProto")
    does = ("Writes the title, description, category, priority or tags of a ticket. With an update_mask it writes exactly "
            "the fields the mask names, so a tag list can be cleared; without one it writes each field sent non-empty.")
    carries = actions.UpdateTicket


class AssignTicket(Rpc):
    rpc = RPC + "AssignTicket"
    host = HOST
    auth = AUTH
    body = ASSIGN
    answers = (
        Answer(Code.OK, TICKET, "the ticket with its assignee and team; an open ticket becomes triaged"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "neither an assignee nor a team was sent, or the assignee is not an agent"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the ticket is closed or cancelled"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff"),
        Answer(Code.NOT_FOUND, STATUS, "no ticket has this id, or the user service knows no such assignee"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.AssignTicket",)
    does = "Hands a ticket to an agent, who brings their team, or routes it to a team. Assigning an open ticket triages it."
    carries = actions.AssignTicket


class TransitionTicket(Rpc):
    rpc = RPC + "TransitionTicket"
    host = HOST
    auth = AUTH
    body = MOVE
    answers = (
        Answer(Code.OK, TICKET, "the ticket in its new status"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "no status was sent"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the desk's path does not lead from the ticket's status to this one"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.TransitionTicket",)
    does = ("Moves a ticket one step along the desk's path: open to triaged or in progress, triaged to in progress or "
            "pending customer, in progress to pending customer or resolved, pending customer back to in progress or "
            "resolved, resolved to closed. A comment sent with the move is written as the agent's public comment.")
    carries = actions.TransitionTicket


class ReopenTicket(Rpc):
    rpc = RPC + "ReopenTicket"
    host = HOST
    auth = AUTH
    body = BY_TICKET
    answers = (
        Answer(Code.OK, TICKET, "the ticket, open again"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the ticket is not resolved, or was resolved longer ago than the reopen window"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller cannot read the ticket, or is not its customer"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.ReopenTicket",)
    does = "The customer says a resolved ticket is not fixed. It opens again, within seven days of its resolution."
    carries = actions.ReopenTicket


class CancelTicket(Rpc):
    rpc = RPC + "CancelTicket"
    host = HOST
    auth = AUTH
    body = CANCEL
    answers = (
        Answer(Code.OK, TICKET, "the ticket, cancelled"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the ticket is already closed or cancelled"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.CancelTicket",)
    does = "Cancels a ticket that is not finished. A reason is kept as an internal note, 'Cancelled: <reason>'."
    carries = actions.CancelTicket


ALL = (CreateTicket, GetTicket, UpdateTicket, AssignTicket, TransitionTicket, ReopenTicket, CancelTicket)
