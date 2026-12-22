# Map Generator

Map Generator draws a random adventure map as a PNG file from a size, a flavor and a seed.

A player who wants a new map runs one command and opens the picture. A person reads this page to learn which part to open when a map looks wrong. The map is a square grid of tiles split into zones. Each zone has one terrain, and holds monsters, loot and sites that fit that terrain. This page covers the parts, the interfaces between them, the path of one map and the invariants.

```mermaid
flowchart LR
    player(["Player"])
    command["Generate Command"]
    generation["Generation"]
    layout["Layout"]
    population["Population"]
    renderer["Renderer"]
    flavor["Flavor"]
    factories["Three factories"]
    catalog["Catalog"]
    json["JSON Catalog"]
    png["PNG Renderer"]

    player -- "1 command" --> command
    command -- "2 generate" --> generation
    generation -- "3 layout" --> layout
    generation -- "4 populate" --> population
    generation -- "5 render" --> renderer
    population -- "6 factories" --> flavor
    population -- "7 pick" --> factories
    factories -- "8 terrain" --> catalog
    json -- "9 implements" --> catalog
    png -- "10 implements" --> renderer
```

## Shape

- **Structure**: ports and adapters, per `hexagonal-architecture` "The three rings" and "1. Dependencies point inward".
  - Entry ring: app
  - Core ring: core
  - Adapter ring: io
- **Structure**: one module per page, per `code-organization` "One page, one module".
  - Language: Python
- **Creation**: one composition root, per `design-patterns` "Composition root". The [Generate Command](map-generator/generating/generate-command.md) is the only part that names a concrete flavor or a concrete adapter.

## Parts

Fourteen parts, in six groups, take a command to a picture.

### Generating

The command a player runs and the steps it starts.

- [Generate Command](map-generator/generating/generate-command.md): reads the command line, picks the flavor and the adapters, starts the generation.
- [Generation](map-generator/generating/generation.md): runs layout, population and rendering in order.

### Terrain

The grid, its zones and their terrains.

- [Layout](map-generator/terrain/layout.md): splits the grid into zones and gives each zone a terrain.
- [World Map](map-generator/terrain/world-map.md): the grid, the zones and the placements, as values.

### Population

What gets placed in a zone, and how each thing is chosen.

- [Population](map-generator/population/population.md): places sites, loot and guards in each zone.
- [Monster Factory](map-generator/population/monster-factory.md): picks the guard for a loot.
- [Loot Factory](map-generator/population/loot-factory.md): picks a loot within a budget.
- [Site Factory](map-generator/population/site-factory.md): picks a site.

### Flavor

The character of a map, as one set of choices.

- [Flavor](map-generator/flavor/flavor.md): gives the three factories that belong together.

### Catalog

The list of what can be placed.

- [Catalog](map-generator/catalog/catalog.md): the port that lists what can be placed on a terrain.
- [Entry](map-generator/catalog/entry.md): a monster, a loot or a site, as values.
- [JSON Catalog](map-generator/catalog/json-catalog.md): reads the catalog from a JSON file.

### Picture

The drawn map.

- [Renderer](map-generator/picture/renderer.md): the port that turns a finished map into a picture.
- [PNG Renderer](map-generator/picture/png-renderer.md): writes the map as a PNG file.

## Interfaces

Each row is one arrow of the diagram, and the pages it links state the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | player to Generate Command | the size, the flavor, the seed and the paths | one line in a terminal | [Generate Command](map-generator/generating/generate-command.md) |
| 2 | Generate Command to Generation | the size and the seed | one call of `generate(size, seed)` | [Generation](map-generator/generating/generation.md) |
| 3 | Generation to Layout | the size and the random source, then a map of zones | one call of `layout(size, rng)` | [Layout](map-generator/terrain/layout.md), [World Map](map-generator/terrain/world-map.md) |
| 4 | Generation to Population | the map and the random source | one call of `populate(world_map, rng)` | [Population](map-generator/population/population.md), [World Map](map-generator/terrain/world-map.md) |
| 5 | Generation to Renderer | the finished map | one call of `render(world_map)` | [Renderer](map-generator/picture/renderer.md), [World Map](map-generator/terrain/world-map.md) |
| 6 | Population to Flavor | a factory of each kind | `monsters()`, `loot()`, `sites()` | [Flavor](map-generator/flavor/flavor.md) |
| 7 | Population to the three factories | one entry for each placement | one creation call per placement | [Monster Factory](map-generator/population/monster-factory.md), [Loot Factory](map-generator/population/loot-factory.md), [Site Factory](map-generator/population/site-factory.md), [Entry](map-generator/catalog/entry.md) |
| 8 | the three factories to Catalog | a terrain, then its entries | `monsters(terrain)`, `loot(terrain)`, `sites(terrain)` | [Catalog](map-generator/catalog/catalog.md), [Entry](map-generator/catalog/entry.md) |
| 9 | JSON Catalog to Catalog | the entries of the file | it implements the port | [JSON Catalog](map-generator/catalog/json-catalog.md) |
| 10 | PNG Renderer to Renderer | the picture as a PNG file | it implements the port | [PNG Renderer](map-generator/picture/png-renderer.md) |

## How it works

Every map takes the same path, whichever size and flavor the player asked for.

1. The Generate Command reads the size, the flavor, the seed and the output path.
2. It builds the JSON Catalog, the flavor that was asked for and the PNG Renderer.
3. Generation seeds one random source from the seed.
4. Layout returns a map of zones with terrains and no placements.
5. Population fills each zone with what the flavor's factories return.
6. The Renderer writes the picture.
7. The command prints the output path and ends.

The table maps each use case of the manual to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](map-generator/manuals/generate.md#u1-draw-a-first-map) draw a first map | every step runs once | [Generation](map-generator/generating/generation.md) |
| [U2](map-generator/manuals/generate.md#u2-draw-the-same-map-again) draw the same map again | one seed fixes every random choice | [Generation](map-generator/generating/generation.md) |
| [U3](map-generator/manuals/generate.md#u3-make-a-harder-map) make a harder map | other factories pick guards and sites | [Flavor](map-generator/flavor/flavor.md) |
| [U4](map-generator/manuals/generate.md#u4-fill-the-map-with-your-own-monsters) use your own monsters | the catalog is read from your file | [JSON Catalog](map-generator/catalog/json-catalog.md) |
| [U5](map-generator/manuals/generate.md#u5-correct-a-size-typed-wrong) a size typed wrong | nothing is drawn | [Generate Command](map-generator/generating/generate-command.md) |
| [U6](map-generator/manuals/generate.md#u6-find-the-fault-in-your-catalog) a fault in your catalog | the file is refused before any map is made | [JSON Catalog](map-generator/catalog/json-catalog.md) |
| [U7](map-generator/manuals/generate.md#u7-write-into-a-folder-that-does-not-exist) a folder that does not exist | the picture cannot be stored | [PNG Renderer](map-generator/picture/png-renderer.md) |

## Invariants

These hold for every map, whatever the player asked for.

- **I1**: the same size, flavor, seed and catalog give the same file, byte for byte.
- **I2**: only an adapter names a file, a path, JSON or PNG.
- **I3**: only the Generate Command names a concrete flavor or a concrete adapter, and only a flavor names a concrete factory.
- **I4**: every placement sits on a free tile of a zone, and its entry lists that zone's terrain.
- **I5**: every loot has its guard on a neighbouring tile.

## Lexicon

- **Flavor**: the character of a map, chosen by the player: classic, treasure or gauntlet.
- **Size**: small, medium or large. The side is 36, 72 or 108 tiles.
- **Seed**: the whole number that fixes every random choice of one map.

## Never knows

Map Generator draws one map as a picture. It never knows the game that will load the map. It draws a picture and writes no game file.
