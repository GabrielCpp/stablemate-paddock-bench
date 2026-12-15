from random import Random

from mapgen.core.catalog import Catalog
from mapgen.core.entry import Role, Site
from mapgen.core.world_map import Terrain


class Settled:
    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def site(self, terrain: Terrain, rng: Random) -> Site:
        sites = self._catalog.sites(terrain)
        weights = [2 if s.role is Role.ECONOMY else 1 for s in sites]
        return rng.choices(sites, weights)[0]
