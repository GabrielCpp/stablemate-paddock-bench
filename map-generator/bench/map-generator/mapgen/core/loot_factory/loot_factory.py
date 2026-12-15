from random import Random
from typing import Protocol

from mapgen.core.entry import Loot
from mapgen.core.world_map import Terrain


class LootFactory(Protocol):
    def loot(self, terrain: Terrain, budget: int, rng: Random) -> Loot | None: ...
