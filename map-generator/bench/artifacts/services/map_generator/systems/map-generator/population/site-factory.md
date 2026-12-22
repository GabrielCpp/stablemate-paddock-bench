# Site Factory

Site Factory picks a site for a zone.

The population asks for a site while it fills a zone. This page covers the variants and the one call.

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

The two variants differ only in which sites they favour on a terrain.

| Variant | Picks |
| --- | --- |
| Settled | a site of the terrain at random, an economy site twice as likely as another |
| Wild | a site of the terrain at random, a shrine or a lair twice as likely as another |

## Contract

The population makes one call for each pick and gets one entry back.

### `site(terrain, rng)`

Picks one site for a zone.

For the population.

- `terrain`: the zone's Terrain.
- `rng`: the random source of the generation.

Returns a Site that lists the terrain.

## Lexicon

- **Settled**: a land of mines and dwellings.
- **Wild**: a land of shrines and lairs.

## Never knows

Site Factory picks one site for one terrain. Site Factory never knows how many sites a zone gets.
