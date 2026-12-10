from datetime import date

from ..endpoints import AssignAsset, CreateAsset, GetAsset, ListMyAssets
from ..fixtures import handed_to, laptop
from ..model.cast import ALEX, CASEY
from .agent_calls import every_agent_call
from ostler.book import Journey


class ACustomerOnlyReadsWhatTheyHold(Journey):
    """Casey is a customer. She cannot add an asset, list or search the inventory, read an
    asset's history or change an asset, even one she holds: she cannot retire it, give it back,
    or send it to repair and back. Each is for agents. Her own list
    and the asset she holds are hers to read."""

    def steps(self, today: date):
        card = laptop("JR-MINE", location="Desk 9C")
        yield CreateAsset(card, by=ALEX)
        yield AssignAsset(handed_to(card, "casey"), by=ALEX)
        yield from every_agent_call(card, by=CASEY)
        yield ListMyAssets(by=CASEY)
        yield GetAsset(card, by=CASEY)
