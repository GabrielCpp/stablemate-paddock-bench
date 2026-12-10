from datetime import date

from ostler.book import Journey

from ..endpoints import AddComment, AssignTicket, CancelTicket, CreateTicket, ListComments, ListHistory, TransitionTicket
from ..fixtures import assign, cancel, comment, move, paging, ticket
from ..model.cast import ALEX, BLAIR, CASEY, MORGAN
from ..model.records import TRIAGED


class TheTicketIsCancelled(Journey):
    """Casey asks for a second monitor, but procurement already ordered one, so Blair cancels the ticket and says why.
    The reason is an internal note: the desk reads it, Casey does not. A cancelled ticket takes no more comments, no
    assignee and no move, and cannot be cancelled twice; Casey cannot cancel a ticket herself."""

    def steps(self, today: date):
        monitor = ticket("Order a second monitor", description="For my desk.")
        yield CreateTicket(monitor, by=CASEY)
        yield CancelTicket(cancel(monitor, "Waiting for budget"), by=CASEY)
        yield CancelTicket(cancel(monitor, "  Procurement already ordered one.  "), by=BLAIR)
        yield ListComments(paging(monitor), by=MORGAN)
        yield ListComments(paging(monitor), by=CASEY)
        yield ListHistory(paging(monitor), by=MORGAN)
        yield CancelTicket(cancel(monitor), by=BLAIR)
        yield AddComment(comment(monitor, "Never mind then."), by=CASEY)
        yield AssignTicket(assign(monitor, "alex"), by=ALEX)
        yield TransitionTicket(move(monitor, TRIAGED), by=ALEX)
        silent = ticket("Old request", description="No longer needed.")
        yield CreateTicket(silent, by=CASEY)
        yield CancelTicket(cancel(silent), by=MORGAN)
        yield ListComments(paging(silent), by=MORGAN)
