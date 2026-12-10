from datetime import date

from ostler.book import Journey

from ..endpoints import GetPolicy, GetTicketSla, ListPolicies, UpsertPolicy
from ..fixtures import as_seeded, named, opened, terms
from ..model.cast import ADMIN, ALEX
from ..outside import Opens


class AnAdminTightensAPolicy(Journey):
    """Hardware tickets of normal priority wait too long. The admin halves their policy to 60 and 480 minutes and
    stops telling the team lead. Casey's next hardware ticket is held to the new targets, and Alex sees the new
    policy among the others. Alex may read policies but not write one. The admin's typos are refused: a category the
    ticket service does not have, a fix due before the first answer, a first answer due at once. The admin then puts
    the policy back as it was, and the next ticket is held to 120 and 960 minutes again."""

    def steps(self, today: date):
        yield GetPolicy(named("hardware", "normal"), by=ALEX)
        yield UpsertPolicy(terms("hardware", "normal", 60, 480, notify_team_lead=False), by=ADMIN)
        sooner = opened("Docking station unplugs itself")
        yield Opens(sooner)
        yield GetTicketSla(sooner, by=ALEX)
        yield ListPolicies(by=ALEX)
        yield UpsertPolicy(terms("hardware", "normal", 30, 240), by=ALEX)
        yield UpsertPolicy(terms("printers", "normal", 60, 480), by=ADMIN)
        yield UpsertPolicy(terms("hardware", "normal", 120, 60), by=ADMIN)
        yield UpsertPolicy(terms("hardware", "normal", 0, 480), by=ADMIN)
        yield UpsertPolicy(as_seeded("hardware", "normal"), by=ADMIN)
        yield GetPolicy(named("hardware", "normal"), by=ALEX)
        later = opened("Keyboard misses keys")
        yield Opens(later)
        yield GetTicketSla(later, by=ALEX)
