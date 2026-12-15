from random import Random

from mapgen.core.catalog import Catalog
from mapgen.core.entry import Loot
from mapgen.core.world_map import Terrain


class Rich:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def loot(self, terrain: Terrain, budget: int, rng: Random) -> Loot | None:
        affordable = [x for x in self._catalog.loot(terrain) if x.value <= budget]
        if not affordable:
            return None
        by_value = sorted(affordable, key=lambda x: x.value)
        return rng.choice(by_value[len(by_value) // 2 :])
