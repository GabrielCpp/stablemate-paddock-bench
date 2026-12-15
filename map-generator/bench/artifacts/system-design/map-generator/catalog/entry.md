# Entry

An entry is one thing the catalog lists and a map can hold: a monster, a loot or a site.

## Shape

- **Structure**: value types, per `python-architecture` "Which typed value" and `code-structure` "3.2".
- **Structure**: no value names a colour, a file or a format, per `hexagonal-architecture` "2. The domain is pure".

## Contract

### `Monster(name, terrains, strength)`

- `name`: the entry's name.
- `terrains`: the terrains it lives on.
- `strength`: a whole number of points.

### `Loot(name, terrains, value)`

- `name`: the entry's name.
- `terrains`: the terrains it lies on.
- `value`: a whole number of points.

### `Site(name, terrains, role)`

- `name`: the entry's name.
- `terrains`: the terrains it stands on.
- `role`: `economy`, `shrine` or `lair`.

## Never knows

An entry never knows where it is placed or how it is drawn.

## Lexicon

- **Role**: what a site is for: economy, shrine or lair.
