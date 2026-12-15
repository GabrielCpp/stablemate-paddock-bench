from random import Random

from mapgen.core.flavor.flavor import Flavor
from mapgen.core.layout import layout
from mapgen.core.population import Population
from mapgen.core.renderer import Renderer
from mapgen.core.world_map import Size, WorldMap


class Generation:
    def __init__(self, flavor: Flavor, renderer: Renderer) -> None:
        self._population = Population(flavor)
        self._renderer = renderer

    def generate(self, size: Size, seed: int) -> WorldMap:
        rng = Random(seed)
        world_map = layout(size, rng)
        world_map = self._population.populate(world_map, rng)
        self._renderer.render(world_map)
        return world_map
