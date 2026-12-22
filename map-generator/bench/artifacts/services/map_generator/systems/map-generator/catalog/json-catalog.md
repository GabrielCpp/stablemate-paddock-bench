# JSON Catalog

JSON Catalog reads the catalog from a JSON file and answers the [Catalog](catalog.md) port.

A player meets it when they bring their own catalog file. This page covers how the file is read and why it is refused.

## Shape

- **Structure**: adapter of Catalog, per `hexagonal-architecture` "The three rings".
- **Structure**: each row of the file is checked field by field and mapped to a value of [Entry](entry.md) inside the adapter, so the shape of the file stays in it, per `code-structure` "3.3".

## Feature

The file is read once, at the start of the command, before any map is made.

1. It reads the whole file when it is built.
2. It refuses a file where a terrain has no monster, no loot or no site.
3. It answers each call from memory, in the order the file lists the entries.

The tool ships one built-in catalog file. The Generate Command passes its path when the player gives none.

## Contract

The Generate Command builds the catalog from a path, and a bad file stops it there.

### `JsonCatalog(path)`

Reads the catalog from one file.

For the generate command.

- `path`: the catalog file.

#### Failure modes

- When the file is missing or is not valid JSON: it raises with the path.
- When an entry lacks a field or names an unknown terrain or role: it raises with the path and the entry's name.
- When a terrain has no entry of one kind: it raises with the terrain and the kind.

## Lexicon

- **Builtin catalog**: the built-in catalog file the tool ships with.

## Never knows

JSON Catalog reads a file and answers the port. JSON Catalog never knows the flavor or the map.
