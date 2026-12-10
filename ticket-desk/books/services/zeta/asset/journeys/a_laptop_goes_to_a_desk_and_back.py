from datetime import date

from ..endpoints import (AssignAsset, CreateAsset, GetAsset, ListAssetHistory, ListMyAssets, MarkInRepair, MarkRepaired,
                         UnassignAsset)
from ..fixtures import handed_to, laptop, under_ticket
from ..model.cast import ALEX, CASEY, DANA
from ostler.book import Journey


class ALaptopGoesToADeskAndBack(Journey):
    """Alex brings a new laptop into stock and hands it to Casey. Casey finds it on her list and
    reads it; Dana, who does not hold it, cannot. The laptop goes to the repair bench under a
    ticket and stays on Casey's list while it is there, then comes back to her. When Alex takes
    it back into stock, Casey can no longer read it, and its history tells the whole story,
    newest first."""

    def steps(self, today: date):
        card = laptop("JR-DESK", location="Desk 4B", notes="Charger in the bag")
        yield CreateAsset(card, by=ALEX)
        yield AssignAsset(handed_to(card, "casey"), by=ALEX)
        yield ListMyAssets(by=CASEY)
        yield GetAsset(card, by=CASEY)
        yield GetAsset(card, by=DANA)
        yield MarkInRepair(under_ticket(card, "TD-6"), by=ALEX)
        yield ListMyAssets(by=CASEY)
        yield MarkRepaired(under_ticket(card, "TD-6"), by=ALEX)
        yield UnassignAsset(card, by=ALEX)
        yield GetAsset(card, by=CASEY)
        yield ListAssetHistory(card, by=ALEX)
