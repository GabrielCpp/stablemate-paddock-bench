# PNG Renderer

PNG Renderer writes a map as a PNG file and answers the [Renderer](renderer.md) port.

A player opens its file to see the map. This page covers how the picture is drawn, its colours and the calls that write it.

## Shape

- **Structure**: adapter of Renderer, per `hexagonal-architecture` "The three rings".

## Feature

The picture is a grid of coloured squares, and the colours tell the player what stands where.

1. Each tile is a square of 8 pixels, filled with its terrain's colour.
2. Each placement is a square of 4 pixels in the middle of its tile. A monster is red, a loot is yellow and a site is blue.
3. The file is written whole, then moved to the output path.

The colours live here and nowhere else.

## Contract

The Generate Command builds the renderer with a path, and the generation then asks it to draw.

### `PngRenderer(path)`

Builds the renderer for one output file.

For the generate command.

- `path`: where the file goes.

### `render(world_map)`

Writes the file.

For the generation.

- `world_map`: a finished [World Map](../terrain/world-map.md).

#### Failure modes

- When the path cannot be written: it raises with the path, and no file is left there.

## Lexicon

- **Terrain colour**: grass is green, swamp is olive, snow is white and lava is dark red.

## Never knows

PNG Renderer only writes a map as a PNG file. PNG Renderer never knows the catalog, the flavor or the seed.
