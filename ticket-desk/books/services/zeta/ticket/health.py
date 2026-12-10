from datetime import date

from ostler.book import Journey

from .endpoints import CreateTicket, GetTicket, ListHistory
from .fixtures import paging, target, ticket
from .model.cast import ALEX, CASEY


class TheDeskAnswers(Journey):
    """What every other journey stands on, read before any of them runs. The oidc mock signs Casey and Alex in, the
    user service knows them, and the ticket store writes and reads: Casey opens a ticket and reads it back, and Alex
    reads its history, which is still empty."""

    def steps(self, today: date):
        probe = ticket("Health check")
        yield CreateTicket(probe, by=CASEY)
        yield GetTicket(target(probe), by=CASEY)
        yield ListHistory(paging(probe), by=ALEX)
