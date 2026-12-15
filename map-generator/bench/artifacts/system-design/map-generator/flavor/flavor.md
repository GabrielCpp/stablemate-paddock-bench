# Flavor

Flavor gives the three factories that belong together for one character of map.

## Shape

- **Creation**: abstract factory, per `design-patterns` "Abstract factory".
  - Family: Flavor
  - Family variant: Classic, Treasure, Gauntlet
  - Product: [Monster Factory](../population/monster-factory.md), [Loot Factory](../population/loot-factory.md), [Site Factory](../population/site-factory.md)
  - Client: [Population](../population/population.md)
  - Chooser: [Generate Command](../generating/generate-command.md)
- **Behaviour**: role with variants, per `code-structure` "1.9" and "1.11".
- **Structure**: the role and each variant are separate modules, and the role imports no variant, per `hexagonal-architecture` "Layout".

## Feature

| Variant | Monsters | Loot | Sites |
| --- | --- | --- | --- |
| Classic | Matched | Modest | Settled |
| Treasure | Matched | Rich | Settled |
| Gauntlet | Fierce | Modest | Wild |

A new flavor is a new variant and a new line in the Generate Command's table. No other part changes.

## Contract

### `Flavor(catalog)`

Builds a flavor on a catalog. Every variant takes the same argument.

For the Generate Command.

- `catalog`: a [Catalog](../catalog/catalog.md).

### `monsters()`

For Population.

Returns a [Monster Factory](../population/monster-factory.md).

### `loot()`

For Population.

Returns a [Loot Factory](../population/loot-factory.md).

### `sites()`

For Population.

Returns a [Site Factory](../population/site-factory.md).

## Never knows

Flavor never knows the map, the zone or the tile. It never places anything.

## Lexicon

- **Classic**: guards match their loot, loot is modest, sites are settled.
- **Treasure**: the same guards and sites as classic, with rich loot.
- **Gauntlet**: fierce guards and wild sites, with modest loot.
