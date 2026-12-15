# Catalog

Catalog lists what can be placed on a terrain.

## Shape

- **Structure**: port, per `hexagonal-architecture` "3. Port purity". It names only a Terrain and the values of [Entry](entry.md).
- **Behaviour**: role with one variant today, per `code-structure` "1.11". The variant is the [JSON Catalog](json-catalog.md).

## Contract

### `monsters(terrain)`

For the Monster Factory.

- `terrain`: a Terrain.

Returns every Monster that lists the terrain, in catalog order. The list is never empty.

### `loot(terrain)`

For the Loot Factory.

- `terrain`: a Terrain.

Returns every Loot that lists the terrain, in catalog order. The list is never empty.

### `sites(terrain)`

For the Site Factory.

- `terrain`: a Terrain.

Returns every Site that lists the terrain, in catalog order. The list is never empty.

## Never knows

Catalog never knows where its entries are stored.

## Lexicon

- **Catalog order**: the order the entries were written in, which keeps a seed's choices stable.
