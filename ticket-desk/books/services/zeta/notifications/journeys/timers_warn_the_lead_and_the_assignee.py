from datetime import date

from ostler.book import Journey

from ..endpoints import ListUnread
from ..fixtures import page, timer
from ..model.cast import BLAIR, MORGAN
from ..outside import ATimerBreaches, ATimerNearsBreach


class TimersWarnTheLeadAndTheAssignee(Journey):
    """A network ticket's first response timer nears its due time: Blair, the network lead, and Alex, its assignee,
    are warned. A workplace ticket nobody is assigned breaches its resolution timer: Morgan, the workplace lead, alone is
    told. Another breaches with Morgan both its lead and its assignee, and Morgan is told once."""

    def steps(self, today: date):
        yield ATimerNearsBreach(timer("TD-8401", "VPN drops every hour", team="network", assignee="alex",
                                      which="first_response"))
        yield ListUnread(page(), by=BLAIR)
        yield ATimerBreaches(timer("TD-8402", "Shared mailbox is down", team="workplace"))
        yield ATimerBreaches(timer("TD-8403", "Badge printer offline", team="workplace", assignee="morgan"))
        yield ListUnread(page(), by=MORGAN)
