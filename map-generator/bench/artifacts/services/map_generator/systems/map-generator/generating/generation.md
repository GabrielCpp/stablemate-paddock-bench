# Generation

Generation makes one map from a size and a seed, and has it rendered.

It is the use case of the system. The [Generate Command](generate-command.md) builds it with a flavor and a renderer, then calls it once.

## Shape

- **Behaviour**: pipeline, per `design-patterns` "Pipeline".
  - Runner: Generation
  - Step: [Layout](../terrain/layout.md), [Population](../population/population.md), [Renderer](../picture/renderer.md)
  - Carried value: [World Map](../terrain/world-map.md)
- **Creation**: entry of the composition root [Generate Command](generate-command.md).
- **Creation**: its two collaborators are constructor arguments typed as the role, per `code-structure` "1.10".

## Feature

One call runs the steps in order, and each step hands its result to the next.

| Step | Does | Hands on |
| --- | --- | --- |
| seed | builds one random source from the seed | the source |
| layout | calls [Layout](../terrain/layout.md) | a map with zones and no placement |
| populate | calls [Population](../population/population.md) | a map with placements |
| render | calls the [Renderer](../picture/renderer.md) | nothing |

Every random choice of a map draws from the one source, in step order.

## Contract

The Generate Command builds the generation once and then asks it for one map.

### `Generation(flavor, renderer)`

Builds the use case.

For the generate command.

For the Generate Command.

- `flavor`: a [Flavor](../flavor/flavor.md).
- `renderer`: a [Renderer](../picture/renderer.md).

### `generate(size, seed)`

Makes one map and renders it.

For the generate command.

For the Generate Command.

- `size`: a [Size](../terrain/world-map.md).
- `seed`: a whole number.

Returns the finished [World Map](../terrain/world-map.md).

#### Failure modes

- When the renderer fails: the failure goes to the caller unchanged.

## Lexicon

- **Step**: one stage of the generation.

## Never knows

Generation runs the steps that make one map. Generation never knows which flavor it was given, what the catalog lists or what the picture's format is.
