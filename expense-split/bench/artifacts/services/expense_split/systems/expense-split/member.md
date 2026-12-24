# Member

A member is one friend of one [Group](group.md).

A person who is in two groups is two members, one in each. This page covers joining a group and seeing who is in it.

## Feature

A member shows the group they are in and the name they go by.

```text
id        91ab...   the number of the member
groupId   3f0c...   the group they are in
name      Ana
```

## Contract

Two items work on the members of a group.

### `join`

Adds a person to a group.

For the friend.

- `name`: the name of the person. Spaces around it are dropped.

Returns the member with their name and an `id`, the number a bill names its payer by. Two people with one name are two members.

#### Failure modes

- When the name is empty or only spaces: the product answers that the name must not be empty, and adds nobody.

### `members`

Shows who is in a group.

For the friend.

Returns every member of that group, in the order they joined, and nobody of another group. A group nobody joined gives an empty list.

## Never knows

A member has a name and a group. A member never knows what they owe. That belongs to [Settlement](settlement.md).
