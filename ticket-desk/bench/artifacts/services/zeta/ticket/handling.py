from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Carries, Condition, Field, From, Gives, Listed, Opaque, Rpc, Writes
from services.third_party.company_sign_in.actors import agent, colleague, customer
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.zeta.ticket.answers import (
    AgentsOnly,
    CustomerOnly,
    InvalidToken,
    MissingCredentials,
    NotResolved,
    RecordChanged,
    TicketFinished,
    TicketNotFound,
    TicketNotYours,
    TicketStays,
)
from services.zeta.ticket.finding import FindTicket, Found, NoTicket, NotYours, OpenToReader
from services.zeta.ticket.model.tickets import StoredTickets, Ticket
from services.zeta.ticket.saving import ChangedMeanwhile, SaveOver
from services.zeta.ticket.tickets import whole

STATUSES = (
    "TICKET_STATUS_TRIAGED", "TICKET_STATUS_IN_PROGRESS", "TICKET_STATUS_PENDING_CUSTOMER", "TICKET_STATUS_RESOLVED",
    "TICKET_STATUS_CLOSED")


class TicketGiven(Answer, code="OK"):
    ticket: dict
    customer: dict
    assignee: None
    watchers: list[dict]


class GetTicket(Rpc):
    """Gives one ticket, with the names of the people on it."""

    method = "ticket.v1.TicketService/GetTicket"
    by = customer
    metadata = {"authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    ticket: OpenToReader.Outcome = From(OpenToReader)
    source = "ticket/server/server.go::GetTicket"

    def result(self) -> TicketGiven | TicketNotFound | TicketNotYours | MissingCredentials | InvalidToken:
        match self.caller:
            case NoToken():
                return MissingCredentials()
            case BadToken():
                return InvalidToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.ticket:
            case NoTicket():
                return TicketNotFound()
            case NotYours():
                return TicketNotYours()
            case Found():
                person = {"sub": Field(str), "name": Field(str)}
                return TicketGiven(ticket=whole, customer=person, assignee=None, watchers=Listed(person))
            case _:
                assert_never(self.ticket)


class Moved(Gives):
    pass


class Stays(Gives):
    pass


class NotAnAgent(Gives):
    pass


class Move(Action):
    """Moves a ticket one step forward for an agent, and leaves it where the step is not allowed."""

    type Outcome = NotAnAgent | NoTicket | Stays | ChangedMeanwhile | Moved
    role: Literal["agent", "customer"] = Condition(
        {"agent": agent, "customer": customer}, code="ticket/service/service.go::staffTicket")
    ticket: FindTicket.Outcome = From(FindTicket)
    to: Literal["in progress", "waiting for the customer", "resolved", "closed"] = Condition(
        {"in progress": Carries(to_status="TICKET_STATUS_IN_PROGRESS"),
         "waiting for the customer": Carries(to_status="TICKET_STATUS_PENDING_CUSTOMER"),
         "resolved": Carries(to_status="TICKET_STATUS_RESOLVED"),
         "closed": Carries(to_status="TICKET_STATUS_CLOSED")},
        code="ticket/domain/transitions.go::CanTransition")
    saved: SaveOver.Outcome = From(SaveOver)
    source = "ticket/service/service.go::Transition"

    def result(self) -> NotAnAgent | NoTicket | Stays | ChangedMeanwhile | tuple[Moved, Writes]:
        if self.role == "customer":
            return NotAnAgent()
        match self.ticket:
            case NoTicket():
                return self.ticket
            case Found(standing=standing):
                pass
            case _:
                assert_never(self.ticket)
        allowed = {
            "open": ("in progress",),
            "in progress": ("waiting for the customer", "resolved"),
            "waiting for the customer": ("in progress", "resolved"),
            "resolved": ("closed",),
            "closed": (),
        }
        if self.to not in allowed[standing]:
            return Stays()
        if isinstance(self.saved, ChangedMeanwhile):
            return self.saved
        return Moved(), Writes(StoredTickets, StoredTickets.Value.KEPT)


class TicketMoved(Answer, code="OK", shape=whole):
    pass


class MoveTicket(Rpc):
    """Moves a ticket to its next status, with a comment for the customer when the agent writes one."""

    method = "ticket.v1.TicketService/TransitionTicket"
    by = agent
    metadata = {"authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id, "to_status": Field(str, one_of=STATUSES), "comment": Field(str, required=False)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    move: Move.Outcome = From(Move)
    source = "ticket/server/server.go::TransitionTicket"

    def result(self) -> TicketMoved | AgentsOnly | TicketNotFound | TicketStays | RecordChanged | MissingCredentials | InvalidToken:
        match self.caller:
            case NoToken():
                return MissingCredentials()
            case BadToken():
                return InvalidToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.move:
            case NotAnAgent():
                return AgentsOnly()
            case NoTicket():
                return TicketNotFound()
            case Stays():
                return TicketStays()
            case ChangedMeanwhile():
                return RecordChanged()
            case Moved():
                return TicketMoved()
            case _:
                assert_never(self.move)


class Reopened(Gives):
    pass


class NotReopened(Gives):
    pass


class NotTheCustomer(Gives):
    pass


class Reopen(Action):
    """Opens a resolved ticket again for the person who opened it first."""

    type Outcome = NotTheCustomer | NoTicket | NotYours | NotReopened | ChangedMeanwhile | Reopened
    whose: Literal["theirs", "somebody else's", "a customer's, read by IT"] = Condition(
        {"theirs": customer, "somebody else's": colleague, "a customer's, read by IT": agent},
        code="ticket/domain/transitions.go::CanReopenTicket")
    ticket: FindTicket.Outcome = From(FindTicket)
    saved: SaveOver.Outcome = From(SaveOver)
    source = "ticket/service/service.go::Reopen"

    def result(self) -> NotTheCustomer | NoTicket | NotYours | NotReopened | ChangedMeanwhile | tuple[Reopened, Writes]:
        match self.ticket:
            case NoTicket():
                return self.ticket
            case Found() if self.whose == "a customer's, read by IT":
                return NotTheCustomer()
            case Found() if self.whose == "somebody else's":
                return NotYours()
            case Found(standing=standing):
                if standing != "resolved":
                    return NotReopened()
                if isinstance(self.saved, ChangedMeanwhile):
                    return self.saved
                return Reopened(), Writes(StoredTickets, StoredTickets.Value.KEPT)
            case _:
                assert_never(self.ticket)


class TicketReopened(Answer, code="OK", shape=whole):
    pass


class ReopenTicket(Rpc):
    """Opens a resolved ticket again, for the person whose problem came back."""

    method = "ticket.v1.TicketService/ReopenTicket"
    by = (customer, agent)
    metadata = {"authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    reopened: Reopen.Outcome = From(Reopen)
    source = "ticket/server/server.go::ReopenTicket"

    def result(self) -> TicketReopened | CustomerOnly | TicketNotFound | TicketNotYours | NotResolved | RecordChanged | MissingCredentials | InvalidToken:
        match self.caller:
            case NoToken():
                return MissingCredentials()
            case BadToken():
                return InvalidToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.reopened:
            case NotTheCustomer():
                return CustomerOnly()
            case NoTicket():
                return TicketNotFound()
            case NotYours():
                return TicketNotYours()
            case NotReopened():
                return NotResolved()
            case ChangedMeanwhile():
                return RecordChanged()
            case Reopened():
                return TicketReopened()
            case _:
                assert_never(self.reopened)


class NoWords(Gives):
    pass


class Finished(Gives):
    pass


class Said(Gives):
    pass


class Say(Action):
    """Keeps a comment on a ticket, and puts a ticket that waits for its customer back in progress when they answer."""

    type Outcome = NoTicket | NotYours | NoWords | Finished | ChangedMeanwhile | Said
    ticket: OpenToReader.Outcome = From(OpenToReader)
    body: Literal["said", "blank"] = Condition(
        {"said": Field(str, least=1, most=4000), "blank": Carries(body="   ")}, code="ticket/service/service.go::AddComment")
    saved: SaveOver.Outcome = From(SaveOver)
    source = "ticket/service/service.go::AddComment"

    def result(self) -> NoTicket | NotYours | NoWords | Finished | ChangedMeanwhile | tuple[Said, Writes]:
        match self.ticket:
            case NoTicket() | NotYours():
                return self.ticket
            case Found(standing=standing):
                if self.body == "blank":
                    return NoWords()
                if standing == "closed":
                    return Finished()
                if isinstance(self.saved, ChangedMeanwhile):
                    return self.saved
                return Said(), Writes(StoredTickets, StoredTickets.Value.KEPT)
            case _:
                assert_never(self.ticket)


remark = {
    "id": Opaque(why="the service makes it"), "ticketId": Ticket.id, "authorId": Field(str), "body": Field(str),
    "internal": Field(bool), "attachmentIds": Listed(Field(str)), "mentions": Listed(Field(str)),
    "createdAt": Opaque(why="the service reads its own clock"),
}


class CommentKept(Answer, code="OK", shape=remark):
    pass


class WordsMissing(Answer, code="INVALID_ARGUMENT", shape="comment text is required"):
    pass


class AddComment(Rpc):
    """Adds what somebody says to a ticket."""

    method = "ticket.v1.TicketService/AddComment"
    by = (customer, agent)
    metadata = {"authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id, "body": Say.body}
    caller: CheckCaller.Outcome = From(CheckCaller)
    said: Say.Outcome = From(Say)
    source = "ticket/server/server.go::AddComment"

    def result(self) -> (CommentKept | WordsMissing | TicketNotFound | TicketNotYours | TicketFinished
                         | RecordChanged | MissingCredentials | InvalidToken):
        match self.caller:
            case NoToken():
                return MissingCredentials()
            case BadToken():
                return InvalidToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.said:
            case NoTicket():
                return TicketNotFound()
            case NotYours():
                return TicketNotYours()
            case NoWords():
                return WordsMissing()
            case Finished():
                return TicketFinished()
            case ChangedMeanwhile():
                return RecordChanged()
            case Said():
                return CommentKept()
            case _:
                assert_never(self.said)
