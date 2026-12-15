from random import Random

from mapgen.core.flavor.flavor import Flavor
from mapgen.core.world_map import Placement, Tile, WorldMap, Zone

SITE_TILES = 150
BUDGET_PER_TILE = 10
NEIGHBOURS = [
    (-1, -1), (0, -1), (1, -1),
    (-1, 0), (1, 0),
    (-1, 1), (0, 1), (1, 1),
]


class Population:
    def __init__(self, flavor: Flavor) -> None:
        self._flavor = flavor

    def populate(self, world_map: WorldMap, rng: Random) -> WorldMap:
        placements: list[Placement] = list(world_map.placements)
        occupied = {p.tile for p in placements}
        for zone in world_map.zones:
            self._fill(zone, placements, occupied, rng)
        return WorldMap(world_map.size, world_map.zones, tuple(placements))

    def _fill(
        self,
        zone: Zone,
        placements: list[Placement],
        occupied: set[Tile],
        rng: Random,
    ) -> None:
        sites = self._flavor.sites()
        loot = self._flavor.loot()
        monsters = self._flavor.monsters()
        for _ in range(max(1, len(zone.tiles) // SITE_TILES)):
            free = [t for t in zone.tiles if t not in occupied]
            if not free:
                break
            tile = rng.choice(free)
            placements.append(Placement(tile, sites.site(zone.terrain, rng)))
            occupied.add(tile)
        side = max(max(t.x, t.y) for t in zone.tiles) + 2
        by_key = {t.y * side + t.x: t for t in zone.tiles}
        order = list(by_key)
        around: dict[int, list[int]] = {}
        for key, tile in by_key.items():
            around[key] = [
                (tile.y + dy) * side + tile.x + dx
                for dx, dy in NEIGHBOURS
                if 0 <= tile.x + dx < side - 1
                and (tile.y + dy) * side + tile.x + dx in by_key
            ]
        taken = {key for key, tile in by_key.items() if tile in occupied}
        eligible = {
            key for key in order
            if key not in taken and any(n not in taken for n in around[key])
        }
        budget = BUDGET_PER_TILE * len(zone.tiles)
        while True:
            options = [key for key in order if key in eligible]
            if not options:
                return
            key = rng.choice(options)
            picked = loot.loot(zone.terrain, budget, rng)
            if picked is None:
                return
            guard_key = rng.choice([n for n in around[key] if n not in taken])
            guard = monsters.monster(zone.terrain, picked.value, rng)
            placements.append(Placement(by_key[key], picked))
            placements.append(Placement(by_key[guard_key], guard))
            for used in (key, guard_key):
                taken.add(used)
                occupied.add(by_key[used])
            for used in (key, guard_key):
                for near in (used, *around[used]):
                    if near in eligible and (
                        near in taken or all(n in taken for n in around[near])
                    ):
                        eligible.discard(near)
            budget -= picked.value
