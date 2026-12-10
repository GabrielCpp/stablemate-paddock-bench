from datetime import date

from ostler.book import Journey

from ..endpoints import ListAtRisk
from ..fixtures import WEEK, asked, handed_to, opened, opened_for, within
from ..model.cast import ALEX, CASEY
from ..outside import HandsToTeam, Moves, Opens


class TheQueueSortsByBreach(Journey):
    """The queue team works three of Casey's tickets: her VPN account is locked, which Alex logged for her by phone as
    an access ticket of high priority (240 business minutes to fix), her laptop will not start (960) and she would like
    a second monitor (2400). Alex asks for the team's timers due within a thousand minutes and gets the VPN first, then the laptop;
    within a week he gets all three, soonest due first; with no window he asks about the next hour and gets none.
    Once the laptop waits on Casey its timer is paused and it leaves the queue. Casey cannot read the queue."""

    def steps(self, today: date):
        vpn = opened_for("VPN account locked", "casey")
        laptop = opened("Laptop will not start")
        monitor = opened("Order a second monitor", "other", "low")
        for ticket in (vpn, laptop, monitor):
            yield Opens(ticket)
            yield HandsToTeam(handed_to(ticket, "queue"))
        yield ListAtRisk(within(1000, "queue"), by=ALEX)
        yield ListAtRisk(within(WEEK, "queue"), by=ALEX)
        yield ListAtRisk(within(0, "queue"), by=ALEX)
        yield Moves(asked(laptop))
        yield ListAtRisk(within(WEEK, "queue"), by=ALEX)
        yield ListAtRisk(within(WEEK, "queue"), by=CASEY)
