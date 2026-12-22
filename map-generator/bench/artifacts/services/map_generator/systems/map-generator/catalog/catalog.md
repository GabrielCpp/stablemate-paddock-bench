# Catalog

Catalog lists what can be placed on a terrain.

The three factories ask it each time they pick an entry. This page covers the three questions it answers.

## Shape

- **Structure**: port, per `hexagonal-architecture` "3. Port purity". It names only a Terrain and the values of [Entry](entry.md).
- **Behaviour**: role with one variant today, per `code-structure` "1.11". The variant is the [JSON Catalog](json-catalog.md).

## Contract

A factory asks for one kind of entry on one terrain and picks from the answer.

### `monsters(terrain)`

Gives the monsters a terrain can hold.

For the monster factory.

- `terrain`: a Terrain.

Returns every Monster that lists the terrain, in catalog order. The list is never empty.

### `loot(terrain)`

Gives the loot a terrain can hold.

For the loot factory.

- `terrain`: a Terrain.

Returns every Loot that lists the terrain, in catalog order. The list is never empty.

### `sites(terrain)`

Gives the sites a terrain can hold.

For the site factory.

- `terrain`: a Terrain.

Returns every Site that lists the terrain, in catalog order. The list is never empty.

## Lexicon

- **Catalog order**: the order the entries were written in, which keeps a seed's choices stable.

## Never knows

Catalog lists what can be placed on a terrain. Catalog never knows where its entries are stored.
