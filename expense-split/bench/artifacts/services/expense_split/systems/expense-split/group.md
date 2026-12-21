# Group

A group is the friends who share their costs, under one name.

A friend starts one for a trip or a flat. They pass its number to the others, and whoever has the number can use the group. This page covers starting a group and finding it again.

## Feature

A group shows its name and its number.

```text
id     3f0c...   the number of the group
name   Lake weekend
```

## Contract

Two items work on a group.

### `start`

Starts a group.

For the friend.

- `name`: what the friends call it. It holds at least one letter or digit.

Returns the group with the name as typed and an `id`, the number that every other request needs.

#### Failure modes

- When the name is empty or only spaces: the product answers that the name must not be empty, and starts no group.

### `find`

Shows a group.

For the friend.

- `id`: the number of the group.

Returns the group with its name.

#### Failure modes

- When no group has that number: the product answers "group not found". It answers the same to every request that names such a group, and keeps nothing of it.

## Never knows

A group has a name. It never knows who is in it. That belongs to [Member](member.md).
