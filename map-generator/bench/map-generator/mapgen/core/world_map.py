from dataclasses import dataclass
from enum import Enum

from mapgen.core.entry import Entry


class Terrain(Enum):
    GRASS = "grass"
    SWAMP = "swamp"
    SNOW = "snow"
    LAVA = "lava"


@dataclass(frozen=True, slots=True)
class Size:
    side: int


@dataclass(frozen=True, slots=True)
class Tile:
    x: int
    y: int


@dataclass(frozen=True, slots=True)
class Zone:
    number: int
    terrain: Terrain
    tiles: tuple[Tile, ...]


@dataclass(frozen=True, slots=True)
class Placement:
    tile: Tile
    entry: Entry


@dataclass(frozen=True, slots=True)
class WorldMap:
    size: Size
    zones: tuple[Zone, ...]
    placements: tuple[Placement, ...]
