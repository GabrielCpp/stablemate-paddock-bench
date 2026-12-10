from datetime import date

from ..endpoints import AssignAsset, CreateAsset, GetAsset, ListAssetHistory, MarkInRepair, MarkRepaired, UpdateAsset
from ..fixtures import handed_to, laptop, under_ticket
from ..model.cast import ALEX
from ostler.book import Journey


class AnAssetIsCorrected(Journey):
    """Alex corrects a laptop's model, notes and warranty end after a repair. Sending the same
    values again changes nothing and writes no history. An empty field keeps its value. Handing
    the laptop to nobody, or to someone the user service does not know, is refused; handing it
    to Dana while it is at the bench is refused too. Back from the bench with no holder, it
    returns to stock."""

    def steps(self, today: date):
        card = laptop("JR-EDIT", location="Repair bench")
        yield CreateAsset(card, by=ALEX)
        card.set(model="ThinkPad X1 Carbon", notes="Screen replaced", warranty_end="2028-06-30T00:00:00Z")
        yield UpdateAsset(card, by=ALEX)
        yield UpdateAsset(card, by=ALEX)
        yield UpdateAsset(card.but(model="", notes=""), by=ALEX)
        yield AssignAsset(handed_to(card, ""), by=ALEX)
        yield AssignAsset(handed_to(card, "nobody-at-all"), by=ALEX)
        yield MarkInRepair(under_ticket(card, "TD-12"), by=ALEX)
        yield AssignAsset(handed_to(card, "dana"), by=ALEX)
        yield MarkRepaired(under_ticket(card, "TD-12"), by=ALEX)
        yield GetAsset(card, by=ALEX)
        yield ListAssetHistory(card, by=ALEX)
