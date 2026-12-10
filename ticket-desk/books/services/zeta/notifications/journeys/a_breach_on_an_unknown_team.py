from datetime import date

from ostler.book import Journey

from ..fixtures import timer
from ..outside import ATimerBreaches, ATimerNearsBreach


class ABreachOnAnUnknownTeam(Journey):
    """A ticket of a team the user service does not know nears and then passes its due time. No lead can be told, but
    Alex, its assignee, should be warned and then told. The dispatcher drops both events instead, a known defect."""

    def steps(self, today: date):
        yield ATimerNearsBreach(timer("TD-8501", "Night shift badge reader", team="night-shift", assignee="alex"))
        yield ATimerBreaches(timer("TD-8501", "Night shift badge reader", team="night-shift", assignee="alex"))
