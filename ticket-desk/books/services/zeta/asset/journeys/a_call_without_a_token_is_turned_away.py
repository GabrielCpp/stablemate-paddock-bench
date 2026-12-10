from datetime import date

from ..endpoints import CreateAsset, GetAsset, ListMyAssets
from ..fixtures import laptop
from ..model.cast import ALEX
from .agent_calls import every_agent_call
from ostler.book import Journey


class ACallWithoutATokenIsTurnedAway(Journey):
    """Alex brings in a laptop. A caller who signed in nowhere then tries every call on it, and
    on the inventory: each is turned away for missing credentials before the service reads it,
    and the laptop is as Alex left it."""

    def steps(self, today: date):
        card = laptop("JR-NOBODY", location="Desk 2A")
        yield CreateAsset(card, by=ALEX)
        yield from every_agent_call(card, by=None)
        yield GetAsset(card, by=None)
        yield ListMyAssets(by=None)
        yield GetAsset(card, by=ALEX)
