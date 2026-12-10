from datetime import date

from ostler.book import Journey

from ..fixtures import opened
from ..model.cast import CASEY
from ..outside import Opens
from .every_call import every_call


class ACustomerIsKeptOutOfTheDesk(Journey):
    """Casey opens a ticket and then tries the desk's own calls. She may read her own ticket's clock, but the
    policies, the queue of tickets at risk and the teams' attainment are for agents, and only an admin writes or
    removes a policy."""

    def steps(self, today: date):
        ticket = opened("Printer queue shows an error", "software")
        yield Opens(ticket)
        yield from every_call(ticket, CASEY)

