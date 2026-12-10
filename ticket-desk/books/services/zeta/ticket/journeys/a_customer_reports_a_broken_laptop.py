from datetime import date

from ostler.book import Journey

from ..endpoints import (AddComment, AssignTicket, CreateTicket, GetTicket, ListComments, ListHistory, ListMyTickets,
                         ListTickets, SearchTickets, TransitionTicket)
from ..fixtures import Mine, assign, comment, filed_under, move, paging, search, tagged, target
from ..model.cast import ALEX, CASEY, MORGAN
from ..model.records import IN_PROGRESS, PENDING_CUSTOMER, RESOLVED


class ACustomerReportsABrokenLaptop(Journey):
    """Casey's laptop will not start. She opens a ticket naming the laptop and finds it first among her own. Alex
    finds it in the queue under its tag and by searching, takes it, which triages it, and starts on it with a word to
    Casey. He asks which dock she uses, which puts the ticket on her; her answer, which mentions him, puts it back in
    progress. Alex resolves it. Casey reads where it stands and what was said, and Morgan reads every change."""

    def steps(self, today: date):
        laptop = tagged("laptop", title="Laptop will not start", asset_ids=("AS-1",))
        yield CreateTicket(laptop, by=CASEY)
        yield ListMyTickets(Mine(), by=CASEY)
        yield ListTickets(filed_under("laptop"), by=ALEX)
        yield SearchTickets(search("laptop"), by=ALEX)
        yield AssignTicket(assign(laptop, "alex"), by=ALEX)
        yield TransitionTicket(move(laptop, IN_PROGRESS, "Looking at it now."), by=ALEX)
        yield TransitionTicket(move(laptop, PENDING_CUSTOMER, "Which dock do you plug it into?"), by=ALEX)
        yield AddComment(comment(laptop, "The thin USB-C one. @alex, the light stays off."), by=CASEY)
        yield GetTicket(target(laptop), by=CASEY)
        yield TransitionTicket(move(laptop, RESOLVED, "Replaced the dock firmware."), by=ALEX)
        yield GetTicket(target(laptop), by=CASEY)
        yield ListComments(paging(laptop), by=CASEY)
        yield ListHistory(paging(laptop), by=MORGAN)
