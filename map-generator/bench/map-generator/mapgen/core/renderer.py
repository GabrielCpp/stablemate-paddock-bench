from typing import Protocol

from mapgen.core.world_map import WorldMap


class Renderer(Protocol):
    def render(self, world_map: WorldMap) -> None: ...
