# Map Generator

Map Generator draws a random adventure map as a PNG file from a size, a flavor and a seed.

A player who wants a new map runs one command and opens the picture. A person reads this page to learn which part to open when a map looks wrong. The map is a square grid of tiles split into zones. Each zone has one terrain, and holds monsters, loot and sites that fit that terrain.

## Shape

- **Structure**: ports and adapters, per `hexagonal-architecture` "The three rings" and "1. Dependencies point inward".
  - Entry ring: app
  - Core ring: core
  - Adapter ring: io
- **Structure**: one module per page, per `code-organization` "One page, one module".
  - Language: Python
- **Creation**: one composition root, per `design-patterns` "Composition root". The [Generate Command](map-generator/generating/generate-command.md) is the only part that names a concrete flavor or a concrete adapter.

## Parts

| Feature | Part | What it does |
| --- | --- | --- |
| [Generating](map-generator/generating/index.md) | [Generate Command](map-generator/generating/generate-command.md) | reads the command line, picks the flavor and the adapters, starts the generation |
| | [Generation](map-generator/generating/generation.md) | runs layout, population and rendering in order |
| [Terrain](map-generator/terrain/index.md) | [Layout](map-generator/terrain/layout.md) | splits the grid into zones and gives each zone a terrain |
| | [World Map](map-generator/terrain/world-map.md) | the grid, the zones and the placements, as values |
| [Population](map-generator/population/index.md) | [Population](map-generator/population/population.md) | places sites, loot and guards in each zone |
| | [Monster Factory](map-generator/population/monster-factory.md) | picks the guard for a loot |
| | [Loot Factory](map-generator/population/loot-factory.md) | picks a loot within a budget |
| | [Site Factory](map-generator/population/site-factory.md) | picks a site |
| [Flavor](map-generator/flavor/index.md) | [Flavor](map-generator/flavor/flavor.md) | gives the three factories that belong together |
| [Catalog](map-generator/catalog/index.md) | [Catalog](map-generator/catalog/catalog.md) | the port that lists what can be placed on a terrain |
| | [Entry](map-generator/catalog/entry.md) | a monster, a loot or a site, as values |
| | [JSON Catalog](map-generator/catalog/json-catalog.md) | reads the catalog from a JSON file |
| [Picture](map-generator/picture/index.md) | [Renderer](map-generator/picture/renderer.md) | the port that turns a finished map into a picture |
| | [PNG Renderer](map-generator/picture/png-renderer.md) | writes the map as a PNG file |

## Interfaces

| # | From | To | Through |
| --- | --- | --- | --- |
| 1 | Generate Command | Generation | [`generate(size, seed)`](map-generator/generating/generation.md) |
| 2 | Generation | Layout | [`layout(size, rng)`](map-generator/terrain/layout.md) |
| 3 | Generation | Population | [`populate(world_map, rng)`](map-generator/population/population.md) |
| 4 | Generation | Renderer | [`render(world_map)`](map-generator/picture/renderer.md) |
| 5 | Population | Flavor | [`monsters()`, `loot()`, `sites()`](map-generator/flavor/flavor.md) |
| 6 | Population | the three factories | one creation call per placement |
| 7 | the three factories | Catalog | [`monsters(terrain)`, `loot(terrain)`, `sites(terrain)`](map-generator/catalog/catalog.md) |
| 8 | JSON Catalog | Catalog | implements it |
| 9 | PNG Renderer | Renderer | implements it |

## How it works

1. The Generate Command reads the size, the flavor, the seed and the output path.
2. It builds the JSON Catalog, the flavor that was asked for and the PNG Renderer.
3. Generation seeds one random source from the seed.
4. Layout returns a map of zones with terrains and no placements.
5. Population fills each zone with what the flavor's factories return.
6. The Renderer writes the picture.

## Invariants

- **I1**: the same size, flavor, seed and catalog give the same file, byte for byte.
- **I2**: only an adapter names a file, a path, JSON or PNG.
- **I3**: only the Generate Command names a concrete flavor, a concrete factory or a concrete adapter.
- **I4**: every placement sits on a free tile of a zone, and its entry lists that zone's terrain.
- **I5**: every loot has its guard on a neighbouring tile.

## Never knows

Map Generator never knows the game that will load the map. It draws a picture and writes no game file.

## Lexicon

- **Flavor**: the character of a map, chosen by the player: classic, treasure or gauntlet.
- **Size**: small, medium or large. The side is 36, 72 or 108 tiles.
- **Seed**: the whole number that fixes every random choice of one map.
