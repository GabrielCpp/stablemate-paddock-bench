from random import Random

from mapgen.core.world_map import Size, Terrain, Tile, WorldMap, Zone

ZONE_COUNTS = {36: 4, 72: 9, 108: 16}


def layout(size: Size, rng: Random) -> WorldMap:
    side = size.side
    count = ZONE_COUNTS[side]
    centres = [(p % side, p // side) for p in rng.sample(range(side * side), count)]
    members: list[list[Tile]] = [[] for _ in centres]
    for y in range(side):
        for x in range(side):
            nearest = min(
                range(count),
                key=lambda n: (x - centres[n][0]) ** 2 + (y - centres[n][1]) ** 2,
            )
            members[nearest].append(Tile(x, y))
    terrains = list(Terrain)
    zones = tuple(
        Zone(number, rng.choice(terrains), tuple(tiles))
        for number, tiles in enumerate(members)
    )
    return WorldMap(size, zones, ())
