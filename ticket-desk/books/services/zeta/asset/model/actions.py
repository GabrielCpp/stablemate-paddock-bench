"""What each call does to the inventory. A change to an asset goes through one path: the caller
must be staff, the asset must exist, the change must suit its status, and then every field the
change moved is written to the asset's history. A change that moves nothing writes nothing."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Create, Show, Transaction, Update

from . import rules
from .records import ASSIGNED, IN_REPAIR, IN_STOCK, RETIRED, STORED, AssetList, AssetRecord, HistoryRecord
from .state import Inventory
from ..fixtures.assets import Asset, Filter, Search

SERVICE = "asset/service/service.go::"
STORE = "asset/store/store.go::"
DOMAIN = "asset/domain/asset.go::"
CHANGE = (SERVICE + "Service.change", SERVICE + "Service.staff", STORE + "Store.Get", STORE + "Store.Save",
          DOMAIN + "NewHistory", DOMAIN + "Asset.Reindex")
PAGED = (SERVICE + "paged", SERVICE + "sortByTag", SERVICE + "Page")

TRACKED = ("holder_id", "location", "model", "notes", "serial", "status", "warranty_end")


def instant(value: str | None) -> str | None:
    """A timestamp as the service answers it: the same instant, in UTC, with a Z."""
    if not value:
        return None
    moment = datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    text = moment.strftime("%Y-%m-%dT%H:%M:%S")
    if moment.microsecond:
        text += "." + f"{moment.microsecond:06d}".rstrip("0")
    return text + "Z"


def _text(record: AssetRecord, field: str) -> str:
    if field == "status":
        return STORED[record.status]
    return getattr(record, field) or ""


def _handle(by: Actor | None) -> str:
    return getattr(by, "handle", "") or ""


def changed(s: Inventory, before: AssetRecord, after: AssetRecord, by: Actor | None, ticket: str | None):
    """The answer of a change: the asset as it now stands, and one history entry per field it moved,
    in the order of the field names. A change that moves nothing answers the asset as it was."""
    moved = [(f, _text(before, f), _text(after, f)) for f in TRACKED if _text(before, f) != _text(after, f)]
    if not moved:
        return Show(before)
    entries = [HistoryRecord(key=str(uuid4()), id=f"{after.id}-{n}", asset_id=after.id, field=f, from_=old, to=new,
                             actor_id=_handle(by), ticket_id=ticket or "")
               for n, (f, old, new) in enumerate(moved)]
    return Transaction(Update(s.assets, after.id, after), *(Create(s.history, e) for e in entries), says=(after,))


class AddAsset(Action[Any, Inventory]):
    """Staff bring a new asset into the inventory. It starts in stock, held by nobody."""

    accept = Asset
    rules = (rules.staff_only, rules.tag_required, rules.kind_required, rules.text_too_long, rules.tag_taken)
    source = (SERVICE + "Service.Create", SERVICE + "Service.staff", STORE + "Store.TagTaken", STORE + "Store.NextID",
              STORE + "Store.Create", STORE + "Store.Get", DOMAIN + "ValidKind")

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None) -> Transaction:
        made = f"AS-{uuid4().hex[:12]}"
        a.set(id=made, asset_id=made)
        record = AssetRecord(id=made, tag=(a.tag or "").strip(), kind=a.kind, model=a.model or "", serial=a.serial or "",
                             status=IN_STOCK, holder_id="", location=a.location or "",
                             purchase_date=instant(a.purchase_date), warranty_end=instant(a.warranty_end),
                             notes=a.notes or "")
        return Transaction(Create(s.assets, record), says=(record,))


class ReadAsset(Action[Any, Inventory]):
    """Anyone reads an asset they hold; staff read any asset."""

    accept = Asset
    rules = (rules.asset_not_found, rules.cannot_read)
    source = (SERVICE + "Service.Get", STORE + "Store.Get", DOMAIN + "Asset.HeldBy")

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None) -> Show:
        return Show(s.asset(a.asset_id))


class EditAsset(Action[Any, Inventory]):
    """Staff correct an asset's model, serial, place, warranty end or notes. A field sent empty keeps its value."""

    accept = Asset
    rules = (rules.staff_only, rules.asset_not_found, rules.edit_retired)
    source = (SERVICE + "Service.Update", *CHANGE)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None):
        before = s.asset(a.asset_id)
        after = replace(before,
                        model=a.model or before.model,
                        serial=a.serial or before.serial,
                        location=a.location or before.location,
                        warranty_end=instant(a.warranty_end) if a.warranty_end else before.warranty_end,
                        notes=a.notes or before.notes)
        return changed(s, before, after, by, None)


class RetireAsset(Action[Any, Inventory]):
    """Staff take an asset out of service for good. Its holder lets go of it, and a reason replaces its notes."""

    accept = Asset
    rules = (rules.staff_only, rules.asset_not_found, rules.already_retired)
    source = (SERVICE + "Service.Retire", *CHANGE)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None):
        before = s.asset(a.asset_id)
        after = replace(before, status=RETIRED, holder_id="", notes=a.reason or before.notes)
        return changed(s, before, after, by, None)


class AssignAsset(Action[Any, Inventory]):
    """Staff hand an asset in stock to a person, or hand an assigned one on to someone else."""

    accept = Asset
    rules = (rules.holder_required, rules.holder_unknown, rules.staff_only, rules.asset_not_found, rules.is_in_repair,
             rules.is_retired)
    source = (SERVICE + "Service.Assign", "internal/userdir/userdir.go::Directory.User", DOMAIN + "CanAssign", *CHANGE)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None):
        before = s.asset(a.asset_id)
        return changed(s, before, replace(before, status=ASSIGNED, holder_id=a.holder_id), by, None)


class UnassignAsset(Action[Any, Inventory]):
    """Staff take an assigned asset back into stock."""

    accept = Asset
    rules = (rules.staff_only, rules.asset_not_found, rules.is_in_stock, rules.is_in_repair, rules.is_retired)
    source = (SERVICE + "Service.Unassign", *CHANGE)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None):
        before = s.asset(a.asset_id)
        return changed(s, before, replace(before, status=IN_STOCK, holder_id=""), by, None)


class SendToRepair(Action[Any, Inventory]):
    """Staff send an asset to the repair bench, under the ticket that asked for it. Its holder keeps it on record."""

    accept = Asset
    rules = (rules.staff_only, rules.asset_not_found, rules.is_in_repair, rules.is_retired)
    source = (SERVICE + "Service.MarkInRepair", *CHANGE)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None):
        before = s.asset(a.asset_id)
        return changed(s, before, replace(before, status=IN_REPAIR), by, a.ticket_id)


class BackFromRepair(Action[Any, Inventory]):
    """Staff bring a repaired asset back: to its holder when it has one, else to stock."""

    accept = Asset
    rules = (rules.staff_only, rules.asset_not_found, rules.is_in_stock, rules.is_assigned, rules.is_retired)
    source = (SERVICE + "Service.MarkRepaired", *CHANGE)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None):
        before = s.asset(a.asset_id)
        status = ASSIGNED if before.holder_id else IN_STOCK
        return changed(s, before, replace(before, status=status), by, a.ticket_id)


def _matches(a: Any, record: AssetRecord) -> bool:
    return ((not a.kind or record.kind == a.kind)
            and (not a.status or record.status == a.status)
            and (not a.holder_id or record.holder_id == a.holder_id)
            and (not a.location or a.location.lower() in record.location.lower()))


class ListInventory(Action[Any, Inventory]):
    """Staff list the inventory by kind, status, holder and place, a page at a time in the order of the tags."""

    accept = Filter
    rules = (rules.staff_only, rules.bad_page_token)
    source = (SERVICE + "Service.List", SERVICE + "Filter.match", STORE + "Store.All", *PAGED)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None) -> Show:
        return Show(s.page_of_assets([r for r in s.assets if _matches(a, r)], a.page_size, a.page_token))


class ListMine(Action[Any, Inventory]):
    """Anyone lists what they hold, in the order of the tags, on one page."""

    source = (SERVICE + "Service.Mine", STORE + "Store.ByHolder", SERVICE + "sortByTag")

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None) -> Show:
        return Show(AssetList(tuple(s.by_tag(r for r in s.assets if r.holder_id and r.holder_id == _handle(by))), None))


def _found(query: str | None, record: AssetRecord) -> bool:
    word = (query or "").strip().lower()
    if not word:
        return True
    return word in record.tag.lower() or word in record.serial.lower() or record.model.lower().startswith(word)


class SearchInventory(Action[Any, Inventory]):
    """Staff look for a word in the tags and the serials, or at the start of the model names."""

    accept = Search
    rules = (rules.staff_only, rules.bad_page_token)
    source = (SERVICE + "Service.Search", DOMAIN + "Asset.Matches", STORE + "Store.All", *PAGED)

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None) -> Show:
        return Show(s.page_of_assets([r for r in s.assets if _found(a.query, r)], a.page_size, a.page_token))


class ReadHistory(Action[Any, Inventory]):
    """Staff read what changed on an asset, newest first."""

    accept = Asset
    rules = (rules.staff_only, rules.asset_not_found, rules.bad_page_token)
    source = (SERVICE + "Service.History", STORE + "Store.Get", STORE + "Store.History", "internal/pagination/pagination.go::Page")

    @staticmethod
    def reduce(a: Any, s: Inventory, by: Actor | None) -> Show:
        return Show(s.page_of_history(a.asset_id, a.page_size, a.page_token))
