# Monster Factory

Monster Factory picks the monster that guards a loot.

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

| Variant | Picks |
| --- | --- |
| Matched | the monster whose strength is nearest the loot's value |
| Fierce | the monster whose strength is nearest twice the loot's value |

A tie is drawn from the random source.

## Contract

### `monster(terrain, value, rng)`

For Population.

- `terrain`: the zone's Terrain.
- `value`: the value of the loot to guard.
- `rng`: the random source of the generation.

Returns a Monster that lists the terrain.

## Never knows

Monster Factory never knows where the guard will stand.

## Lexicon

- **Matched**: a guard as strong as its loot is valuable.
- **Fierce**: a guard twice as strong as its loot is valuable.
