# Renderer

Renderer turns a finished map into a picture.

The generation meets the renderer last, when the map is full. This page covers the one call a picture has to answer.

## Shape

- **Structure**: port, per `hexagonal-architecture` "3. Port purity".
- **Behaviour**: step of the pipeline [Generation](../generating/generation.md).
- **Behaviour**: role with one variant today, per `code-structure` "1.11". The variant is the [PNG Renderer](png-renderer.md).

## Contract

The generation hands over the finished map and waits for the picture to be stored.

### `render(world_map)`

Draws a finished map as a picture.

For the generation.

- `world_map`: a finished [World Map](../terrain/world-map.md).

Returns nothing.

#### Failure modes

- When the picture cannot be stored: it raises, and leaves no partial picture.

## Lexicon

- **Picture**: the drawn form of a map.

## Never knows

Renderer only turns a map into a picture. Renderer never knows how the map was made.
