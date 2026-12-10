from datetime import date

from ostler.book import Journey

from ..endpoints import (AddComment, AssignTicket, CreateTicket, GetQueueSummary, GetTicket, ListComments, ListHistory, ListMyTickets,
                         ListTickets, SearchTickets)
from ..fixtures import Mine, Query, assign, comment, internal_note, long_title, paging, search, target, ticket, uncategorised, untitled, urgent
from ..model.cast import ADMIN, CASEY, DANA


class ACustomerStaysInHerLane(Journey):
    """What a customer may not do. Casey cannot mark her ticket critical, open one with no title, a title too long or
    no category, read the queue, search it, count it, read a ticket's history, hand her ticket to an agent, or write an internal note. Dana cannot
    read Casey's ticket or its comments, nor comment on it. A call with no token is turned away at the gate, and a
    ticket nobody opened is not found."""

    def steps(self, today: date):
        yield CreateTicket(urgent(title="Everything is down"), by=CASEY)
        yield CreateTicket(untitled(), by=CASEY)
        yield CreateTicket(long_title(), by=CASEY)
        yield CreateTicket(uncategorised(), by=CASEY)
        router = ticket("Router blinks red")
        yield CreateTicket(router, by=CASEY)
        yield ListTickets(Query(), by=CASEY)
        yield SearchTickets(search("router"), by=CASEY)
        yield GetQueueSummary(by=CASEY)
        yield ListHistory(paging(router), by=CASEY)
        yield AssignTicket(assign(router, "alex"), by=CASEY)
        yield AddComment(internal_note(router, "Note to self"), by=CASEY)
        yield AddComment(comment(router, "   "), by=CASEY)
        yield AddComment(comment(router, "x" * 4001), by=CASEY)
        yield GetTicket(target(router), by=DANA)
        yield ListComments(paging(router), by=DANA)
        yield AddComment(comment(router, "Same here"), by=DANA)
        yield GetTicket(target(router), by=None)
        yield ListMyTickets(Mine(), by=None)
        yield GetTicket(target("TD-0"), by=CASEY)
        yield GetQueueSummary(by=ADMIN)
