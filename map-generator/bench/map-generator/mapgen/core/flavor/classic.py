from mapgen.core.catalog import Catalog
from mapgen.core.loot_factory.modest import Modest
from mapgen.core.loot_factory.loot_factory import LootFactory
from mapgen.core.monster_factory.matched import Matched
from mapgen.core.monster_factory.monster_factory import MonsterFactory
from mapgen.core.site_factory.settled import Settled
from mapgen.core.site_factory.site_factory import SiteFactory


class Classic:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def monsters(self) -> MonsterFactory:
        return Matched(self._catalog)

    def loot(self) -> LootFactory:
        return Modest(self._catalog)

    def sites(self) -> SiteFactory:
        return Settled(self._catalog)
