from random import Random

from mapgen.core.catalog import Catalog
from mapgen.core.entry import Monster
from mapgen.core.world_map import Terrain


class Fierce:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def monster(self, terrain: Terrain, value: int, rng: Random) -> Monster:
        monsters = self._catalog.monsters(terrain)
        gap = min(abs(m.strength - 2 * value) for m in monsters)
        nearest = [m for m in monsters if abs(m.strength - 2 * value) == gap]
        if len(nearest) > 1:
            return rng.choice(nearest)
        return nearest[0]
