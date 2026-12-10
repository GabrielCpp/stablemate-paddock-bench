from datetime import date

from ..endpoints import AssignAsset, CreateAsset, ListAssetHistory, UnassignAsset
from ..fixtures import handed_to, monitor, page
from ..model.cast import ALEX
from ostler.book import Journey


class TheHistoryIsReadAPageAtATime(Journey):
    """Alex brings in a monitor, hands it to Dana and takes it back. Read three entries a page,
    its history gives the three newest changes and a token, and the token leads to the oldest
    one on the last page."""

    def steps(self, today: date):
        screen = monitor("JR-PAGES", location="Back office B")
        yield CreateAsset(screen, by=ALEX)
        yield AssignAsset(handed_to(screen, "dana"), by=ALEX)
        yield UnassignAsset(screen, by=ALEX)
        yield ListAssetHistory(page(screen, 3), by=ALEX)
        yield ListAssetHistory(page(screen, 3, 3), by=ALEX)
