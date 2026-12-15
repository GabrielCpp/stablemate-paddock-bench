# JSON Catalog

JSON Catalog reads the catalog from a JSON file and answers the [Catalog](catalog.md) port.

## Shape

- **Structure**: adapter of Catalog, per `hexagonal-architecture` "The three rings".
- **Structure**: the file's shape is read into the adapter's own types and then mapped to the values of [Entry](entry.md), per `code-structure` "3.3".

## Feature

1. It reads the whole file when it is built.
2. It refuses a file where a terrain has no monster, no loot or no site.
3. It answers each call from memory, in the order the file lists the entries.

The tool ships one built-in catalog file. The Generate Command passes its path when the player gives none.

## Contract

### `JsonCatalog(path)`

For the Generate Command.

- `path`: the catalog file.

#### Failure modes

- When the file is missing or is not valid JSON: it raises with the path.
- When an entry lacks a field or names an unknown terrain or role: it raises with the path and the entry's name.
- When a terrain has no entry of one kind: it raises with the terrain and the kind.

## Never knows

JSON Catalog never knows the flavor or the map.

## Lexicon

- **Built-in catalog**: the catalog file the tool ships with.
