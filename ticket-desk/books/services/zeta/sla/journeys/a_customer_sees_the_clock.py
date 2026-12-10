from datetime import date

from ostler.book import Journey

from ..endpoints import GetTicketSla
from ..fixtures import handed_to, opened
from ..model.cast import ALEX, CASEY, DANA
from ..outside import HandsToTeam, Opens


class ACustomerSeesTheClock(Journey):
    """Casey's laptop will not start. She opens a hardware ticket of normal priority and reads its clock: the desk
    owes her a first answer within 120 business minutes and a fix within 960, and both timers run. Dana, another
    customer, cannot read Casey's ticket. Alex hands the ticket to the front desk team, which is the desk's first
    answer: Casey reads the clock again and the response timer has stopped while the resolution timer runs on."""

    def steps(self, today: date):
        ticket = opened("Laptop will not start")
        yield Opens(ticket)
        yield GetTicketSla(ticket, by=CASEY)
        yield GetTicketSla(ticket, by=DANA)
        yield HandsToTeam(handed_to(ticket, "front"))
        yield GetTicketSla(ticket, by=CASEY)
        yield GetTicketSla(ticket, by=ALEX)
