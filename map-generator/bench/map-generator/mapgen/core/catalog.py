from typing import Protocol

from mapgen.core.entry import Loot, Monster, Site
from mapgen.core.world_map import Terrain


class Catalog(Protocol):
    def monsters(self, terrain: Terrain) -> list[Monster]: ...

    def loot(self, terrain: Terrain) -> list[Loot]: ...

    def sites(self, terrain: Terrain) -> list[Site]: ...
