from datetime import date

from ostler.book import Journey

from .endpoints import GetMe, GetPreferences, GetUser, ListTeams
from .fixtures import myself, person
from .model.cast import ADMIN, ALEX, DANA, MORGAN


class TheStandingAccountsAnswer(Journey):
    """What every other journey stands on, read before any of them runs. The identity provider signs
    the seeded people in, each finds their own profile, an admin reads a customer's, an agent sees
    the two seeded teams and a customer reads her notification choices."""

    def steps(self, today: date):
        yield GetMe(by=ALEX)
        yield GetUser(person("casey"), by=ADMIN)
        yield ListTeams(by=MORGAN)
        yield GetPreferences(myself(), by=DANA)
