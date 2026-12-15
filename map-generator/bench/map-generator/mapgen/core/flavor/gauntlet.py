from mapgen.core.catalog import Catalog
from mapgen.core.loot_factory.modest import Modest
from mapgen.core.loot_factory.loot_factory import LootFactory
from mapgen.core.monster_factory.fierce import Fierce
from mapgen.core.monster_factory.monster_factory import MonsterFactory
from mapgen.core.site_factory.wild import Wild
from mapgen.core.site_factory.site_factory import SiteFactory


class Gauntlet:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def monsters(self) -> MonsterFactory:
        return Fierce(self._catalog)

    def loot(self) -> LootFactory:
        return Modest(self._catalog)

    def sites(self) -> SiteFactory:
        return Wild(self._catalog)
