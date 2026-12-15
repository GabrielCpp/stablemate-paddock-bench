# Population

Population places sites, loot and guards in every zone of a map.

It decides where things go and how many. The [Flavor](../flavor/flavor.md) it was built with decides which things.

## Shape

- **Creation**: client of the abstract factory [Flavor](../flavor/flavor.md).
- **Creation**: client of the factories [Monster Factory](monster-factory.md), [Loot Factory](loot-factory.md) and [Site Factory](site-factory.md).
- **Behaviour**: step of the pipeline [Generation](../generating/generation.md).
- **Behaviour**: pure function over the map and the random source, per `code-structure` "4.2".

## Feature

For each zone, in zone order:

1. It places one site per 150 tiles of the zone, and at least one. Each site comes from the [Site Factory](site-factory.md).
2. It gives the zone a loot budget of 10 points per tile.
3. It picks a free tile that has a free neighbour. It asks the [Loot Factory](loot-factory.md) for a loot within the budget left.
4. It asks the [Monster Factory](monster-factory.md) for a guard for that loot, and places the guard on the neighbour.
5. It repeats from step 3 until the loot factory returns nothing or no such tile is left.

## Contract

### `Population(flavor)`

Builds the step.

For Generation.

- `flavor`: a [Flavor](../flavor/flavor.md).

### `populate(world_map, rng)`

Returns the map with its placements.

For Generation.

- `world_map`: a [World Map](../terrain/world-map.md) with zones.
- `rng`: the random source of the generation.

Returns a World Map.

## Never knows

Population never knows which flavor it holds or what the catalog lists. It never chooses an entry.

## Lexicon

- **Guard**: the monster placed beside a loot.
- **Budget**: the loot points a zone has left.
