from typing import Protocol

from mapgen.core.loot_factory.loot_factory import LootFactory
from mapgen.core.monster_factory.monster_factory import MonsterFactory
from mapgen.core.site_factory.site_factory import SiteFactory


class Flavor(Protocol):
    def monsters(self) -> MonsterFactory: ...

    def loot(self) -> LootFactory: ...

    def sites(self) -> SiteFactory: ...
