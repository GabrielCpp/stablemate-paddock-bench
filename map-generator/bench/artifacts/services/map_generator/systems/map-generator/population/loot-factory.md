# Loot Factory

Loot Factory picks a loot that fits what a zone has left to spend.

The population asks for a loot while a zone has points left. This page covers the variants and the one call.

## Shape

- **Creation**: factory, per `design-patterns` "Factory".
  - Factory: Loot Factory
  - Factory variant: Modest, Rich
  - Product: [Loot](../catalog/entry.md)
  - Client: [Population](population.md)
- **Creation**: product of the abstract factory [Flavor](../flavor/flavor.md).
- **Behaviour**: role with variants, per `code-structure` "1.9" and "1.11".
- **Structure**: the role and each variant are separate modules, and the role imports no variant, per `hexagonal-architecture` "Layout".

## Feature

Both variants start from the loot of the terrain whose value is within the budget.

| Variant | Picks |
| --- | --- |
| Modest | any of them, at random |
| Rich | one of the more valuable half, at random |

## Contract

The population makes one call for each pick and gets one entry back.

### `loot(terrain, budget, rng)`

Picks one loot within the budget.

For the population.

- `terrain`: the zone's Terrain.
- `budget`: the points the zone has left.
- `rng`: the random source of the generation.

Returns a Loot that lists the terrain and costs no more than the budget, or nothing when none fits.

## Lexicon

- **Modest**: loot of any value the budget allows.
- **Rich**: loot from the more valuable half of what the budget allows.

## Never knows

Loot Factory picks one loot that the budget allows. Loot Factory never knows what the zone already holds.
