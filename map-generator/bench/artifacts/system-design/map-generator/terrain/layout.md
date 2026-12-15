# Layout

Layout splits the grid into zones and gives each zone a terrain.

## Shape

- **Behaviour**: pure function, per `code-structure` "4.2". It reads its arguments and the random source, and nothing else.
- **Behaviour**: step of the pipeline [Generation](../generating/generation.md).

## Feature

1. It picks one centre tile per zone at random. A small map has 4 zones, a medium map 9 and a large map 16.
2. Each tile joins the zone whose centre is nearest. A tie goes to the lower zone number.
3. Each zone gets one terrain at random.

## Contract

### `layout(size, rng)`

Returns a map with its zones and no placement.

For Generation.

- `size`: a [Size](world-map.md).
- `rng`: the random source of the generation.

Returns a [World Map](world-map.md).

## Never knows

Layout never knows the catalog or the flavor.

## Lexicon

- **Centre**: the tile a zone grows from.
