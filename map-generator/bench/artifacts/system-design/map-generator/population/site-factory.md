# Site Factory

Site Factory picks a site for a zone.

## Shape

- **Creation**: factory, per `design-patterns` "Factory".
  - Factory: Site Factory
  - Factory variant: Settled, Wild
  - Product: [Site](../catalog/entry.md)
  - Client: [Population](population.md)
- **Creation**: product of the abstract factory [Flavor](../flavor/flavor.md).
- **Behaviour**: role with variants, per `code-structure` "1.9" and "1.11".
- **Structure**: the role and each variant are separate modules, and the role imports no variant, per `hexagonal-architecture` "Layout".

## Feature

| Variant | Picks |
| --- | --- |
| Settled | a site of the terrain at random, an economy site twice as likely as another |
| Wild | a site of the terrain at random, a shrine or a lair twice as likely as another |

## Contract

### `site(terrain, rng)`

For Population.

- `terrain`: the zone's Terrain.
- `rng`: the random source of the generation.

Returns a Site that lists the terrain.

## Never knows

Site Factory never knows how many sites a zone gets.

## Lexicon

- **Settled**: a land of mines and dwellings.
- **Wild**: a land of shrines and lairs.
