from datetime import date

from ostler.book import Journey

from .endpoints import GetTicketSla, ListPolicies
from .fixtures import opened
from .model.cast import ALEX
from .outside import Opens


class TheClockStartsForANewTicket(Journey):
    """What every other journey stands on, read before any of them runs. Alex signs in and the SLA service knows him
    as staff through the user service; he reads the policies the seed wrote. Casey opens a ticket at the ticket
    service, the bus carries the news to the SLA clock, and Alex finds both of its timers running."""

    def steps(self, today: date):
        ticket = opened("Health check: the clock starts")
        yield ListPolicies(by=ALEX)
        yield Opens(ticket)
        yield GetTicketSla(ticket, by=ALEX)
