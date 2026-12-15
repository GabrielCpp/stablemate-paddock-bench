# Renderer

Renderer turns a finished map into a picture.

## Shape

- **Structure**: port, per `hexagonal-architecture` "3. Port purity".
- **Behaviour**: step of the pipeline [Generation](../generating/generation.md).
- **Behaviour**: role with one variant today, per `code-structure` "1.11". The variant is the [PNG Renderer](png-renderer.md).

## Contract

### `render(world_map)`

For Generation.

- `world_map`: a finished [World Map](../terrain/world-map.md).

Returns nothing.

#### Failure modes

- When the picture cannot be stored: it raises, and leaves no partial picture.

## Never knows

Renderer never knows how the map was made.

## Lexicon

- **Picture**: the drawn form of a map.
