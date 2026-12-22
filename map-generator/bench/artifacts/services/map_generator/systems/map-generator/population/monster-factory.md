# Monster Factory

Monster Factory picks the monster that guards a loot.

The population asks for a guard each time it places a loot. This page covers the variants and the one call.

## Shape

- **Creation**: factory, per `design-patterns` "Factory".
  - Factory: Monster Factory
  - Factory variant: Matched, Fierce
  - Product: [Monster](../catalog/entry.md)
  - Client: [Population](population.md)
- **Creation**: product of the abstract factory [Flavor](../flavor/flavor.md).
- **Behaviour**: role with variants, per `code-structure` "1.9" and "1.11".
- **Structure**: the role and each variant are separate modules, and the role imports no variant, per `hexagonal-architecture` "Layout".

## Feature

The two variants differ only in how strong a guard they pick for a loot.

| Variant | Picks |
| --- | --- |
| Matched | the monster whose strength is nearest the loot's value |
| Fierce | the monster whose strength is nearest twice the loot's value |

A tie is drawn from the random source.

## Contract

The population makes one call for each pick and gets one entry back.

### `monster(terrain, value, rng)`

Picks the guard for one loot.

For the population.

- `terrain`: the zone's Terrain.
- `value`: the value of the loot to guard.
- `rng`: the random source of the generation.

Returns a Monster that lists the terrain.

## Lexicon

- **Matched**: a guard as strong as its loot is valuable.
- **Fierce**: a guard twice as strong as its loot is valuable.

## Never knows

Monster Factory picks one guard for one loot. Monster Factory never knows where the guard will stand.
