from ostler.servicebook import Journey
from services.third_party.company_sign_in.actors import colleague, customer
from services.zeta.mobile_gateway.conversation import ReplyKept, SendReply
from services.zeta.mobile_gateway.tickets import ListTickets, ReadTicket, Tickets, TicketShown
from services.zeta.ticket.proving.fixtures import an_open_ticket


class ATicketShowsOnItsOwnersPhoneAlone(Journey):
    """Somebody who opened a ticket finds it on their phone, and a colleague does not find it on theirs."""

    def steps(self):
        opened = yield an_open_ticket()
        mine = yield ListTickets.by(customer, expect=Tickets)
        assert opened.id in [each["id"] for each in mine.tickets]
        theirs = yield ListTickets.by(colleague, expect=Tickets)
        assert opened.id not in [each["id"] for each in theirs.tickets]


class AReplyIsOnTheTicketAfterwards(Journey):
    """What somebody replies is on the ticket the next time they read it, once and as their own."""

    def steps(self):
        opened = yield an_open_ticket()
        yield SendReply.by(customer, ticket_id=opened.id, body="It was in my other bag", expect=ReplyKept)
        read = yield ReadTicket.by(customer, ticket_id=opened.id, expect=TicketShown)
        assert [each["mine"] for each in read.comments if each["body"] == "It was in my other bag"] == [True]
