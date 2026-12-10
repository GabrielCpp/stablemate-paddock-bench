from collections.abc import Iterator

from ..endpoints import (AssignAsset, CreateAsset, ListAssetHistory, ListAssets, MarkInRepair, MarkRepaired, RetireAsset,
                         SearchAssets, UnassignAsset, UpdateAsset)
from ..fixtures import Asset, at, handed_to, laptop, looking_for, under_ticket
from ostler.book import Actor


def every_agent_call(card: Asset, by: Actor | None) -> Iterator:
    """Every call only an agent may make, tried on one card and on the inventory where it stands."""
    yield CreateAsset(laptop(f"{card.tag}-2", location=card.location), by=by)
    yield UpdateAsset(card.but(notes="Changed by a caller who may not"), by=by)
    yield RetireAsset(card, by=by)
    yield AssignAsset(handed_to(card, "dana"), by=by)
    yield UnassignAsset(card, by=by)
    yield MarkInRepair(under_ticket(card, "TD-1"), by=by)
    yield MarkRepaired(under_ticket(card, "TD-1"), by=by)
    yield ListAssets(at(card.location), by=by)
    yield SearchAssets(looking_for(card.tag), by=by)
    yield ListAssetHistory(card, by=by)
