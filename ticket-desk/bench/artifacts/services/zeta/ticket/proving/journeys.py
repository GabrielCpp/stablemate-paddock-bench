from ostler.servicebook import Journey
from services.third_party.company_sign_in.actors import agent, colleague, customer
from services.zeta.ticket.handling import (
    AddComment, CommentKept, GetTicket, MoveTicket, ReopenTicket, TicketGiven,
)
from services.zeta.ticket.answers import TicketStays
from services.zeta.ticket.proving.fixtures import a_closed_ticket, a_resolved_ticket, a_ticket_in_progress, a_waiting_ticket, an_open_ticket
from services.zeta.ticket.tickets import ListMyTickets, MyTickets


class ATicketIsListedForItsOwnerAlone(Journey):
    """Somebody who opened a ticket finds it in their list, and nobody else finds it in theirs."""

    def steps(self):
        opened = yield an_open_ticket()
        mine = yield ListMyTickets.by(customer, expect=MyTickets)
        assert opened.id in [each["id"] for each in mine.tickets]
        theirs = yield ListMyTickets.by(colleague, expect=MyTickets)
        assert opened.id not in [each["id"] for each in theirs.tickets]


class ACommentLeavesTheTicketInProgress(Journey):
    """IT says something on a ticket it works on, and the ticket its owner reads after is still in progress."""

    def steps(self):
        moved = yield a_ticket_in_progress()
        yield AddComment.by(agent, ticket_id=moved.id, body="We found it", expect=CommentKept)
        read = yield GetTicket.by(customer, ticket_id=moved.id, expect=TicketGiven)
        assert read.ticket["status"] == "TICKET_STATUS_IN_PROGRESS"


class AnOpenTicketIsNotResolvedAtOnce(Journey):
    """IT cannot resolve a ticket nobody has worked on."""

    def steps(self):
        opened = yield an_open_ticket()
        yield MoveTicket.by(agent, ticket_id=opened.id, to_status="TICKET_STATUS_RESOLVED", expect=TicketStays)
        read = yield GetTicket.by(customer, ticket_id=opened.id, expect=TicketGiven)
        assert read.ticket["status"] == "TICKET_STATUS_OPEN"


class AnAnswerPutsTheTicketBackInProgress(Journey):
    """The customer answers, and the ticket that waited for them is in progress again."""

    def steps(self):
        waiting = yield a_waiting_ticket()
        yield AddComment.by(customer, ticket_id=waiting.id, body="The third floor", expect=CommentKept)
        read = yield GetTicket.by(customer, ticket_id=waiting.id, expect=TicketGiven)
        assert read.ticket["status"] == "TICKET_STATUS_IN_PROGRESS"


class OnlyTheCustomerReopens(Journey):
    """IT cannot reopen a ticket for its customer."""

    def steps(self):
        resolved = yield a_resolved_ticket()
        yield ReopenTicket.by(agent, ticket_id=resolved.id, expect=ReopenTicket.case(whose="a customer's, read by IT"))
        read = yield GetTicket.by(customer, ticket_id=resolved.id, expect=TicketGiven)
        assert read.ticket["status"] == "TICKET_STATUS_RESOLVED"


class OpenTicketsComeFirst(Journey):
    """A ticket closed a moment ago is listed after every ticket still open."""

    def steps(self):
        yield an_open_ticket()
        closed = yield a_closed_ticket()
        read = yield GetTicket.by(customer, ticket_id=closed.id, expect=TicketGiven)
        assert read.ticket["status"] == "TICKET_STATUS_CLOSED"
        mine = yield ListMyTickets.by(customer, page_size=100, expect=MyTickets)
        ended = [each["status"] in ("TICKET_STATUS_CLOSED", "TICKET_STATUS_CANCELLED") for each in mine.tickets]
        assert True in ended and ended == sorted(ended)
