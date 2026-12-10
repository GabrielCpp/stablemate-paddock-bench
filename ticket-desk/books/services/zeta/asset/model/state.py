"""The asset service's state: the assets a play made and the history of each."""

from __future__ import annotations

from ostler.book import Collection, Index, State, Unique

from . import rules
from .paging import paged
from .records import AssetList, AssetRecord, HistoryList, HistoryRecord


class Inventory(State):
    rules = (rules.not_signed_in,)

    assets = Collection(AssetRecord, Unique("id"), Index("holder_id"))
    history = Collection(HistoryRecord, Unique("key"), Index("asset_id"))

    def rows(self) -> tuple[object, ...]:
        """The service watches no list: every answer carries the asset it is about, so the play
        reads each asset through the calls it makes and never the whole inventory."""
        return ()

    def asset(self, asset_id: str | None) -> AssetRecord | None:
        return self.assets.get(asset_id or "") if asset_id else None

    def by_tag(self, rows) -> list[AssetRecord]:
        return sorted(rows, key=lambda a: a.tag)

    def page_of_assets(self, rows, requested: int | None, token: str | None) -> AssetList:
        items, following = paged(self.by_tag(rows), requested, token)
        return AssetList(items, following)

    def history_of(self, asset_id: str) -> list[HistoryRecord]:
        return list(reversed([h for h in self.history if h.asset_id == asset_id]))

    def page_of_history(self, asset_id: str, requested: int | None, token: str | None) -> HistoryList:
        items, following = paged(self.history_of(asset_id), requested, token)
        return HistoryList(items, following)
