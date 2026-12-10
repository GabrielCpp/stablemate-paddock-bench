from datetime import date

from ostler.book import Journey

from ..endpoints import DeletePolicy, GetPolicy, GetTicketSla, UpsertPolicy
from ..fixtures import handed_to, named, opened, raised_to, terms
from ..model.cast import ADMIN, ALEX
from ..outside import HandsToTeam, Opens, Reprioritises


class APriorityGetsItsOwnPolicy(Journey):
    """No policy covers hardware tickets of high priority. Alex raises Casey's broken laptop to high: with no policy
    of its own, it falls under the first policy of its priority, access, and must be fixed within 240 minutes. The
    admin writes a hardware/high policy of 45 and 300 minutes. When Alex raises a second laptop ticket, it is held to
    300. The admin then removes the policy; reading or removing it again finds nothing."""

    def steps(self, today: date):
        first = opened("Laptop fan is loud")
        yield Opens(first)
        yield HandsToTeam(handed_to(first, "bench"))
        yield GetPolicy(named("hardware", "high"), by=ALEX)
        yield Reprioritises(raised_to(first, "high"))
        yield GetTicketSla(first, by=ALEX)
        yield UpsertPolicy(terms("hardware", "high", 45, 300), by=ADMIN)
        yield GetPolicy(named("hardware", "high"), by=ALEX)
        second = opened("Laptop hinge is cracked")
        yield Opens(second)
        yield Reprioritises(raised_to(second, "high"))
        yield GetTicketSla(second, by=ALEX)
        yield DeletePolicy(named("hardware", "high"), by=ADMIN)
        yield GetPolicy(named("hardware", "high"), by=ALEX)
        yield DeletePolicy(named("hardware", "high"), by=ADMIN)
