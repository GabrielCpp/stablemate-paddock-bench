from datetime import date

from ostler.book import Journey

from ..fixtures import opened
from ..outside import Opens
from .every_call import every_call


class ACallWithoutATokenIsTurnedAway(Journey):
    """Casey opens a ticket. A caller who signed in nowhere then tries every call of the service: each is turned
    away for missing credentials before the service reads it."""

    def steps(self, today: date):
        ticket = opened("Phone cannot join the guest network", "network")
        yield Opens(ticket)
        yield from every_call(ticket, None)
