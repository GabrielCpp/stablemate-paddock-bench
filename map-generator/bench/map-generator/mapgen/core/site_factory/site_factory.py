from random import Random
from typing import Protocol

from mapgen.core.entry import Site
from mapgen.core.world_map import Terrain


class SiteFactory(Protocol):
    def site(self, terrain: Terrain, rng: Random) -> Site: ...
