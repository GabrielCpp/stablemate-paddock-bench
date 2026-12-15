# PNG Renderer

PNG Renderer writes a map as a PNG file and answers the [Renderer](renderer.md) port.

## Shape

- **Structure**: adapter of Renderer, per `hexagonal-architecture` "The three rings".

## Feature

1. Each tile is a square of 8 pixels, filled with its terrain's colour.
2. Each placement is a square of 4 pixels in the middle of its tile. A monster is red, a loot is yellow and a site is blue.
3. The file is written whole, then moved to the output path.

The colours live here and nowhere else.

## Contract

### `PngRenderer(path)`

For the Generate Command.

- `path`: where the file goes.

### `render(world_map)`

Writes the file.

#### Failure modes

- When the path cannot be written: it raises with the path, and no file is left there.

## Never knows

PNG Renderer never knows the catalog, the flavor or the seed.

## Lexicon

- **Terrain colour**: grass is green, swamp is olive, snow is white and lava is dark red.
