from ostler.servicebook import Journey
from services.third_party.company_sign_in.actors import agent, colleague, customer
from services.zeta.ticket.handling import AddComment, CommentKept, GetTicket, TicketGiven
from services.zeta.ticket.proving.fixtures import a_ticket_in_progress, an_open_ticket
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
