# Generate Command

The Generate Command draws one map and writes it as a PNG file.

A player runs it once per map. It is the only part that knows the names a player types and the only part that chooses concrete parts. It decides nothing about the map.

## Shape

- **Creation**: composition root, per `design-patterns` "Composition root".
  - Root: Generate Command
  - Built part: [JSON Catalog](../catalog/json-catalog.md), [PNG Renderer](../picture/png-renderer.md), Classic, Treasure, Gauntlet
  - Entry: [Generation](generation.md)
- **Creation**: chooser of the abstract factory [Flavor](../flavor/flavor.md). One table maps each flavor name to its variant.
- **Behaviour**: command, per `python-cli` "Exit codes".

## Feature

The command does its work in a fixed order, from the typed words to the call that draws.

1. It reads the options and refuses an unknown size or flavor.
2. It builds the [JSON Catalog](../catalog/json-catalog.md) from the catalog path.
3. It looks up the flavor variant by name and builds it with the catalog.
4. It builds the [PNG Renderer](../picture/png-renderer.md) with the output path.
5. It builds Generation with the flavor and the renderer, and calls `generate(size, seed)`.

## Contract

The player has one command, and types it once for each map they want.

### `mapgen generate --size <size> --flavor <flavor> --seed <seed> --out <path> [--catalog <path>]`

Draws one map.

For the player.

- `--size <size>`: small, medium or large.
- `--flavor <flavor>`: classic, treasure or gauntlet.
- `--seed <seed>`: a whole number.
- `--out <path>`: where the PNG file goes.
- `--catalog <path>`: a catalog file to use in place of the built-in one.

The same size, flavor, seed and catalog give the same file, byte for byte.

Returns exit code 0 and prints the output path.

#### Failure modes

- When a size or a flavor is unknown: exit code 2, and the message lists the names it accepts.
- When the catalog cannot be read or is refused: exit code 1, and the message names the file and the first fault.
- When the output path cannot be written: exit code 1, and no file is left at the path.

## Lexicon

- **Flavor name**: the word a player types to choose a flavor.

## Never knows

The Generate Command turns the typed words into one drawn map. The Generate Command never knows what a zone or a placement is. It passes names and paths.
