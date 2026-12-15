from random import Random
from typing import Protocol

from mapgen.core.entry import Monster
from mapgen.core.world_map import Terrain


class MonsterFactory(Protocol):
    def monster(self, terrain: Terrain, value: int, rng: Random) -> Monster: ...
