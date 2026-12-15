from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mapgen.core.world_map import Terrain


class Role(Enum):
    ECONOMY = "economy"
    SHRINE = "shrine"
    LAIR = "lair"


@dataclass(frozen=True, slots=True)
class Monster:
    name: str
    terrains: frozenset[Terrain]
    strength: int


@dataclass(frozen=True, slots=True)
class Loot:
    name: str
    terrains: frozenset[Terrain]
    value: int


@dataclass(frozen=True, slots=True)
class Site:
    name: str
    terrains: frozenset[Terrain]
    role: Role


type Entry = Monster | Loot | Site
