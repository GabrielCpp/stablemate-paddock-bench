"""One matrix: an asset in each status it can take, against every call that reads or moves it.
An asset in repair is told apart by whether a person still holds it, because coming back from
repair returns it to that person."""

from __future__ import annotations

from datetime import date
from typing import Any, Callable

from ostler.book import Axes, Impossible, Scene

from ..endpoints import (AssignAsset, CreateAsset, GetAsset, ListAssetHistory, ListAssets, ListMyAssets, MarkInRepair,
                         MarkRepaired, RetireAsset, SearchAssets, UnassignAsset, UpdateAsset)
from ..fixtures import at, handed_to, laptop, looking_for, on, retired_for, under_ticket
from .cast import ADMIN, ALEX, CASEY, DANA
from .records import ASSIGNED, IN_REPAIR, IN_STOCK, RETIRED, AssetRecord
from .state import Inventory

TODAY = date(2026, 11, 19)
TAG = "CELL-1"
PLACE = "Cell bench"


def _card():
    return laptop(TAG, location=PLACE)


def _in_stock(today: date):
    yield CreateAsset(_card(), by=ALEX)


def _assigned(today: date):
    card = _card()
    yield CreateAsset(card, by=ALEX)
    yield AssignAsset(handed_to(card, "casey"), by=ALEX)


def _in_repair(today: date):
    card = _card()
    yield CreateAsset(card, by=ALEX)
    yield MarkInRepair(under_ticket(card, "TD-6"), by=ALEX)


def _in_repair_held(today: date):
    card = _card()
    yield CreateAsset(card, by=ALEX)
    yield AssignAsset(handed_to(card, "casey"), by=ALEX)
    yield MarkInRepair(under_ticket(card, "TD-6"), by=ALEX)


def _retired(today: date):
    card = _card()
    yield CreateAsset(card, by=ALEX)
    yield RetireAsset(retired_for(card, "Cracked screen"), by=ADMIN)


SCENES = (
    Scene("(none)", "the play made no asset", lambda today: ()),
    Scene("in stock", f"{TAG} is in stock, held by nobody", _in_stock),
    Scene("assigned", f"{TAG} is assigned to Casey", _assigned),
    Scene("in repair", f"{TAG} is in repair and nobody holds it", _in_repair),
    Scene("in repair, held", f"{TAG} is in repair and Casey still holds it", _in_repair_held),
    Scene("retired", f"{TAG} is retired", _retired),
)


def scene_of(m: Inventory, a: AssetRecord) -> str:
    if a.status == IN_REPAIR:
        return "in repair, held" if a.holder_id else "in repair"
    return {IN_STOCK: "in stock", ASSIGNED: "assigned", RETIRED: "retired"}[a.status]


def told_apart(m: Inventory) -> str:
    first = next((a for a in m.assets if a.tag == TAG), None)
    return "(none)" if first is None else scene_of(m, first)


def _on_cell(make: Callable[[AssetRecord], Any]) -> Callable[[Inventory], Any]:
    def build(m: Inventory) -> Any:
        record = next((a for a in m.assets if a.tag == TAG), None)
        if record is None:
            return Impossible("the play made no asset to aim the call at")
        return make(record)
    return build


ACTIONS = {
    "create another": lambda m: CreateAsset(laptop("CELL-2", location=PLACE), by=ALEX),
    "read, by staff": _on_cell(lambda a: GetAsset(on(a), by=ALEX)),
    "read, by its holder": _on_cell(lambda a: GetAsset(on(a), by=CASEY)),
    "read, by another customer": _on_cell(lambda a: GetAsset(on(a), by=DANA)),
    "edit the notes": _on_cell(lambda a: UpdateAsset(on(a, notes="Checked at the bench"), by=ALEX)),
    "edit, by a customer": _on_cell(lambda a: UpdateAsset(on(a, notes="Mine now"), by=CASEY)),
    "retire": _on_cell(lambda a: RetireAsset(on(a, reason="End of life"), by=ADMIN)),
    "assign to Dana": _on_cell(lambda a: AssignAsset(on(a, holder_id="dana"), by=ALEX)),
    "unassign": _on_cell(lambda a: UnassignAsset(on(a), by=ALEX)),
    "send to repair": _on_cell(lambda a: MarkInRepair(on(a, ticket_id="TD-9"), by=ALEX)),
    "back from repair": _on_cell(lambda a: MarkRepaired(on(a, ticket_id="TD-9"), by=ALEX)),
    "read its history": _on_cell(lambda a: ListAssetHistory(on(a), by=ALEX)),
    "list its place": lambda m: ListAssets(at(PLACE), by=ALEX),
    "search its tag": lambda m: SearchAssets(looking_for(TAG), by=ALEX),
    "list what Casey holds": lambda m: ListMyAssets(by=CASEY),
}

MATRICES = (
    Axes[Inventory]("asset", TODAY, SCENES, ACTIONS, told_apart, state_of=scene_of, entities=lambda m: m.assets),
)
