# World Map

World Map holds the grid, its zones and what stands on them.

Every step of the generation passes it on. This page covers the values that make up a map and the words for its tiles.

## Shape

- **Structure**: value types, per `python-architecture` "Which typed value" and `code-structure` "3.2". Each one is immutable and carries no behaviour beyond reading itself.
- **Structure**: no value names a colour, a file or a format, per `hexagonal-architecture` "2. The domain is pure".

## Contract

A map is built from a few values, and every step reads the same ones.

### `Size(side)`

The length of one edge of the grid.

For the engine.

- `side`: the number of tiles on one edge: 36, 72 or 108.

### `Tile(x, y)`

One square of the grid.

For the engine.

- `x`: the column, from 0.
- `y`: the row, from 0.

### `Zone(number, terrain, tiles)`

A group of tiles that share one terrain.

For the engine.

- `number`: the zone's rank, from 0.
- `terrain`: a Terrain.
- `tiles`: the tiles of the zone.

### `Placement(tile, entry)`

One entry standing on one tile.

For the engine.

- `tile`: where it sits.
- `entry`: an [Entry](../catalog/entry.md).

### `WorldMap(size, zones, placements)`

The whole map as one value.

For the engine.

- `size`: a Size.
- `zones`: every zone. Each tile belongs to one zone.
- `placements`: every placement. No two share a tile.

## Lexicon

- **Terrain**: grass, swamp, snow or lava.
- **Free tile**: a tile with no placement.
- **Neighbour**: one of the eight tiles around a tile.

## Never knows

World Map holds what a map is. World Map never knows how a map is drawn or where an entry came from.
