# Delivery

Delivery takes each message from the bus and puts its event in the list once.

A reader never sees a delivery. They see its result, a new row a few seconds after something happened. The bus may bring the same message twice, because it repeats what it is not sure of. This page covers what happens to a message.

## Lifecycle

A message waits until its event is kept. A message that cannot be kept is tried again, then set aside for the operator.

```mermaid
stateDiagram-v2
    [*] --> waiting: published
    waiting --> kept: store
    waiting --> waiting: the list cannot be written
    waiting --> aside: refused too often
```

## Contract

The bus calls one item for each message it brings.

### `store`

Puts the [event](event.md) of one message in the [Event List](event-list.md), with the moment it arrived.

For the engine.

#### Failure modes

- When the event is already in the list: the bus gives each event an id and keeps it when it brings the message again, so the same id is the same event. The list keeps the first one, at its first moment, and no second row shows. Two orders have two ids, so both show.
- When the message is no event: no row shows, and the message is set aside after a few tries.
- When the list cannot be written: the message comes again, so the event shows later and is not lost.

## Never knows

Delivery brings each event to the list once. It never knows who reads the list or in what order. That belongs to the [Event List](event-list.md).
