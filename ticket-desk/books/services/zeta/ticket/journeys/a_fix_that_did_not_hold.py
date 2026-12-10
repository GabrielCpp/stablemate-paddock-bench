from datetime import date

from ostler.book import Journey

from ..endpoints import AddComment, AssignTicket, CreateTicket, GetTicket, ListHistory, ReopenTicket, TransitionTicket
from ..fixtures import assign, comment, move, paging, software, target
from ..model.cast import ALEX, BLAIR, CASEY
from ..model.records import CLOSED, IN_PROGRESS, RESOLVED, TRIAGED


class AFixThatDidNotHold(Journey):
    """Casey's mail client crashes. Alex resolves it, but it crashes again the next morning, so Casey reopens it; Alex
    cannot reopen it for her. The second fix holds and the ticket is closed. A closed ticket stays closed: Casey cannot
    reopen it or add to it, Alex cannot hand it to Blair or move it back, and the history shows every step."""

    def steps(self, today: date):
        mail = software()
        yield CreateTicket(mail, by=CASEY)
        yield ReopenTicket(target(mail), by=CASEY)
        yield AssignTicket(assign(mail, "alex"), by=ALEX)
        yield TransitionTicket(move(mail, RESOLVED), by=ALEX)
        yield TransitionTicket(move(mail, IN_PROGRESS), by=ALEX)
        yield TransitionTicket(move(mail, RESOLVED, "Removed the old add-in."), by=ALEX)
        yield ReopenTicket(target(mail), by=ALEX)
        yield ReopenTicket(target(mail), by=CASEY)
        yield GetTicket(target(mail), by=CASEY)
        yield TransitionTicket(move(mail, TRIAGED), by=ALEX)
        yield TransitionTicket(move(mail, IN_PROGRESS), by=ALEX)
        yield TransitionTicket(move(mail, RESOLVED, "Reinstalled the client."), by=ALEX)
        yield TransitionTicket(move(mail, CLOSED), by=ALEX)
        yield ReopenTicket(target(mail), by=CASEY)
        yield AddComment(comment(mail, "It crashed again."), by=CASEY)
        yield AssignTicket(assign(mail, "blair"), by=ALEX)
        yield TransitionTicket(move(mail, IN_PROGRESS), by=ALEX)
        yield ListHistory(paging(mail), by=BLAIR)
