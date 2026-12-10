"""What the asset service keeps: one asset per piece of equipment or licence, and the history of
every change made to it. A reader tells an asset's states apart by its `status`, and whether a
person holds it by its `holder_id`."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

KINDS = ("ASSET_KIND_LAPTOP", "ASSET_KIND_MONITOR", "ASSET_KIND_PHONE", "ASSET_KIND_PERIPHERAL", "ASSET_KIND_LICENSE")

IN_STOCK = "ASSET_STATUS_IN_STOCK"
ASSIGNED = "ASSET_STATUS_ASSIGNED"
IN_REPAIR = "ASSET_STATUS_IN_REPAIR"
RETIRED = "ASSET_STATUS_RETIRED"
STATUSES = (IN_STOCK, ASSIGNED, IN_REPAIR, RETIRED)

STORED = {IN_STOCK: "in_stock", ASSIGNED: "assigned", IN_REPAIR: "in_repair", RETIRED: "retired"}
"""The status as the service stores it, which is what a history entry and a refusal quote."""

SET_BY_THE_CLOCK = "1970-01-01T00:00:00Z"


@dataclass(frozen=True)
class AssetRecord:
    """One asset. `id` is `AS-<n>`, issued from the service's counter. The tag is the label on the
    sticker, unique in the inventory whatever its case."""

    source: ClassVar[tuple[str, ...]] = (
        "asset/domain/asset.go::Asset",
        "asset/domain/asset.go::Asset.Reindex",
        "asset/domain/asset.go::ValidKind",
        "asset/domain/asset.go::AssetPK",
        "asset/domain/asset.go::TagLockPK",
        "asset/domain/asset.go::TagLockSK",
        "asset/domain/asset.go::TagLock",
        "asset/domain/asset.go::NewTagLock",
        "asset/app/seed.go::Container.Seed",
        "asset/domain/warranty.go::WarrantyExpiring",
        "asset/domain/warranty.go::ParseWindow",
        "asset/store/store.go::Spec",
        "asset/store/store.go::Store.Create",
        "asset/store/store.go::Store.NextID",
        "asset/store/store.go::Store.Get",
    )

    id: str
    tag: str
    kind: str
    model: str
    serial: str
    status: str
    holder_id: str
    location: str
    purchase_date: str | None
    warranty_end: str | None
    notes: str
    created_at: str = SET_BY_THE_CLOCK
    updated_at: str = SET_BY_THE_CLOCK

    @property
    def stored_status(self) -> str:
        return STORED[self.status]


@dataclass(frozen=True)
class HistoryRecord:
    """One field one change moved, from its old text to its new one, with who moved it and the
    ticket the change was made under. One change writes one entry per field it moved, in the
    order of the field names."""

    source: ClassVar[tuple[str, ...]] = (
        "asset/domain/asset.go::History",
        "asset/domain/asset.go::NewHistory",
        "asset/store/store.go::Store.Save",
        "asset/store/store.go::Store.History",
    )

    key: str
    id: str
    asset_id: str
    field: str
    from_: str
    to: str
    actor_id: str
    ticket_id: str
    at: str = SET_BY_THE_CLOCK


@dataclass(frozen=True)
class AssetList:
    """One page of assets, in the order of their tags, and the token of the next page."""

    assets: tuple[AssetRecord, ...]
    next_page_token: str | None


@dataclass(frozen=True)
class HistoryList:
    """One page of an asset's history, newest first, and the token of the next page."""

    entries: tuple[HistoryRecord, ...]
    next_page_token: str | None


class Person:
    """A person the user service knows, named by the sub it issued. The asset service stores
    only the sub, as an asset's holder."""


class Label:
    """A word printed on an asset, its tag or its serial, which a search looks for."""


class TicketRef:
    """A ticket of the ticket service, named by the id it issued. The asset service only writes
    it on the history of a repair."""


class Place:
    """Where an asset stands, which a list filters on."""
