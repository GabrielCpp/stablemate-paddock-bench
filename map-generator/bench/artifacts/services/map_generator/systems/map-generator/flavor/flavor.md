# Flavor

Flavor gives the three factories that belong together for one character of map.

A player picks a flavor by name, and the population asks it for its factories. This page covers the three variants and what each one gives.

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

Each variant names one factory of each kind, and the table is the whole difference.

| Variant | Monsters | Loot | Sites |
| --- | --- | --- | --- |
| Classic | Matched | Modest | Settled |
| Treasure | Matched | Rich | Settled |
| Gauntlet | Fierce | Modest | Wild |

A new flavor is a new variant and a new line in the Generate Command's table. No other part changes.

## Contract

The Generate Command builds one flavor, and the population asks it for each factory.

### `Flavor(catalog)`

Builds a flavor on a catalog. Every variant takes the same argument.

For the generate command.

For the Generate Command.

- `catalog`: a [Catalog](../catalog/catalog.md).

### `monsters()`

Gives the monster factory of the flavor.

For the population.

Returns a [Monster Factory](../population/monster-factory.md).

### `loot()`

Gives the loot factory of the flavor.

For the population.

Returns a [Loot Factory](../population/loot-factory.md).

### `sites()`

Gives the site factory of the flavor.

For the population.

Returns a [Site Factory](../population/site-factory.md).

## Lexicon

- **Classic**: guards match their loot, loot is modest, sites are settled.
- **Treasure**: the same guards and sites as classic, with rich loot.
- **Gauntlet**: fierce guards and wild sites, with modest loot.

## Never knows

Flavor gives the three factories that belong together. Flavor never knows the map, the zone or the tile. It never places anything.
