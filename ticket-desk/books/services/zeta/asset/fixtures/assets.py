"""What a caller sends about assets. One `Asset` stands for one piece of equipment through every
call made on it: the create that brings it in, then each change by its id. A `Filter` narrows the
inventory and a `Search` looks for a word in it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from ..model.records import AssetRecord
from ..model.paging import page_token


@dataclass(eq=False)
class Asset(Fixture):
    tag: str | None = None
    kind: str | None = None
    model: str | None = None
    serial: str | None = None
    location: str | None = None
    purchase_date: str | None = None
    warranty_end: str | None = None
    notes: str | None = None
    id: str | None = None
    asset_id: str | None = None
    holder_id: str | None = None
    reason: str | None = None
    ticket_id: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return self.tag or self.asset_id or "(no tag)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Asset]:
        known = tuple(on(record) for record in state.assets)
        return (*known, laptop("EX-NEW"))


@dataclass(eq=False)
class Filter(Fixture):
    kind: str | None = None
    status: str | None = None
    holder_id: str | None = None
    location: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return ", ".join(f"{k}={v}" for k, v in vars(self).items() if v is not None and k != "id") or "(everything)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Filter]:
        return tuple(Filter(location=place) for place in sorted({a.location for a in state.assets})) or (Filter(location="EX-PLACE"),)


@dataclass(eq=False)
class Search(Fixture):
    query: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    def __str__(self) -> str:
        return self.query or "(everything)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Search]:
        return tuple(Search(query=a.tag) for a in state.assets) or (Search(query="EX-NEW"),)


def laptop(tag: str, **fields: Any) -> Asset:
    """A laptop bought last year with a warranty to the end of next year, kept in storage."""
    base = dict(tag=tag, kind="ASSET_KIND_LAPTOP", model="ThinkPad X1", serial="SN-0001", location="Back office",
                purchase_date="2025-03-10T00:00:00Z", warranty_end="2027-12-31T00:00:00Z")
    return Asset(**{**base, **fields})


def monitor(tag: str, **fields: Any) -> Asset:
    """A monitor with no purchase date and no warranty on record."""
    return Asset(**{**dict(tag=tag, kind="ASSET_KIND_MONITOR", model="UltraSharp 27", serial="SN-0002", location="Back office"), **fields})


def licence(tag: str, **fields: Any) -> Asset:
    """A software seat, which stands nowhere but in the cloud."""
    return Asset(**{**dict(tag=tag, kind="ASSET_KIND_LICENSE", model="Office suite seat", serial="SN-0003", location="Cloud"), **fields})


def on(record: AssetRecord, **fields: Any) -> Asset:
    """The asset a stored record stands for, addressed by its id."""
    return Asset.of(record, asset_id=record.id, **fields)


def handed_to(asset: Asset, holder: str) -> Asset:
    """One attempt to hand the asset to a person."""
    return asset.but(holder_id=holder)


def under_ticket(asset: Asset, ticket: str) -> Asset:
    """One repair call made under a ticket."""
    return asset.but(ticket_id=ticket)


def retired_for(asset: Asset, reason: str) -> Asset:
    """One attempt to retire the asset, with the reason written over its notes."""
    return asset.but(reason=reason)


def page(asset: Asset, size: int, offset: int = 0) -> Asset:
    """One page of the asset's history: `size` entries from `offset`."""
    return asset.but(page_size=size, page_token=page_token(offset) if offset else None)


def at(place: str, **fields: Any) -> Filter:
    """The inventory at one place, which a list matches as a part of the location."""
    return Filter(location=place, **fields)


def looking_for(word: str, **fields: Any) -> Search:
    return Search(query=word, **fields)


def next_page(listing: Filter | Search, size: int, offset: int) -> Any:
    """The page of `size` that starts at `offset`, with the token the service gave for it."""
    return listing.but(page_size=size, page_token=page_token(offset) if offset else None)


__all__ = ["Asset", "Filter", "Search", "laptop", "monitor", "licence", "on", "handed_to", "under_ticket", "retired_for",
           "page", "at", "looking_for", "next_page"]
