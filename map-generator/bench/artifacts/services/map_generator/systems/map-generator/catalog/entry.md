# Entry

An entry is one thing the catalog lists and a map can hold: a monster, a loot or a site.

The catalog hands entries out, and the map keeps the ones that were picked. This page covers the three kinds and their fields.

## Shape

- **Structure**: value types, per `python-architecture` "Which typed value" and `code-structure` "3.2".
- **Structure**: no value names a colour, a file or a format, per `hexagonal-architecture` "2. The domain is pure".

## Contract

Each kind of entry carries a name, its terrains and one value of its own.

### `Monster(name, terrains, strength)`

A creature that can guard a loot.

For the engine.

- `name`: the entry's name.
- `terrains`: the terrains it lives on.
- `strength`: a whole number of points.

### `Loot(name, terrains, value)`

A treasure that costs points of a zone's budget.

For the engine.

- `name`: the entry's name.
- `terrains`: the terrains it lies on.
- `value`: a whole number of points.

### `Site(name, terrains, role)`

A place that stands in a zone.

For the engine.

- `name`: the entry's name.
- `terrains`: the terrains it stands on.
- `role`: economy, shrine or lair.

## Lexicon

- **Role**: what a site is for: economy, shrine or lair.

## Never knows

An entry is one thing a map can hold. An entry never knows where it is placed or how it is drawn.
