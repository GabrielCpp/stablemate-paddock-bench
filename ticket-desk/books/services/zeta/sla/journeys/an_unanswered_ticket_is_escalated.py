from datetime import date

from ostler.book import Journey

from ..endpoints import GetTicketSla, UpsertPolicy
from ..fixtures import as_seeded, opened, response_of, terms
from ..model.cast import ADMIN, ALEX
from ..outside import Escalates, Opens


class AnUnansweredTicketIsEscalated(Journey):
    """Nobody answered Casey's broken laptop in time, and the clock announces the breach. The escalation raises the
    ticket from normal to high: its timers now run on the targets of high priority, 30 and 240 minutes. A second
    breach of the same ticket raises nothing more, since a ticket is escalated once. The admin then turns escalation
    off for software tickets of normal priority: a breach of Casey's email ticket leaves its priority and its targets
    as they were. The admin turns it back on."""

    def steps(self, today: date):
        laptop = opened("Laptop will not start")
        yield Opens(laptop)
        yield Escalates(response_of(laptop))
        yield GetTicketSla(laptop, by=ALEX)
        yield Escalates(response_of(laptop))
        yield GetTicketSla(laptop, by=ALEX)
        yield UpsertPolicy(terms("software", "normal", 120, 960, raise_priority=False), by=ADMIN)
        mail = opened("Email client keeps crashing", "software")
        yield Opens(mail)
        yield Escalates(response_of(mail))
        yield GetTicketSla(mail, by=ALEX)
        yield UpsertPolicy(as_seeded("software", "normal"), by=ADMIN)
