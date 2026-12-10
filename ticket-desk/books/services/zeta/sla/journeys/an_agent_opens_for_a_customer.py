from datetime import date

from ostler.book import Journey

from ..endpoints import GetTicketSla
from ..fixtures import opened_for
from ..model.cast import CASEY, DANA
from ..outside import Answers, Cancels, Opens


class AnAgentOpensForACustomer(Journey):
    """Dana is locked out of the HR portal and phones the desk. Alex opens an access ticket of high priority for her:
    he has already spoken to her, so the response timer stops as the ticket opens, and the fix is due within 240
    minutes. Dana reads her ticket's clock; Casey cannot. Alex writes to Dana, which changes nothing more. Dana gets
    in on her own and Alex cancels the ticket: both timers stop."""

    def steps(self, today: date):
        ticket = opened_for("Locked out of the HR portal", "dana")
        yield Opens(ticket)
        yield GetTicketSla(ticket, by=DANA)
        yield GetTicketSla(ticket, by=CASEY)
        yield Answers(ticket)
        yield Cancels(ticket)
        yield GetTicketSla(ticket, by=DANA)
