# Events Page

The Events Page shows the event list in a browser and keeps it up to date by itself.

A reader opens the page and leaves it open while they work. They look up when they need to know whether something happened. They never press a button to see more, so what they see must be true at that moment. This page covers how the page opens, how it stays current and what it says when something is down.

## Lifecycle

The page shows its last answer until a newer one comes. A failure adds a warning and takes no row away.

```mermaid
stateDiagram-v2
    [*] --> current: open
    current --> current: refresh
    current --> warned: no answer
    warned --> current: refresh
```

## Contract

The reader does one thing, and the page does the other by itself.

### `open`

Shows the [Event List](event-list.md) as a table named Events, one row per event with its type, its source and the moment it was stored.

For the reader.

#### Failure modes

- When the reader is not signed in: the page sends them to [Sign In](sign-in.md) and shows no event.
- When nothing has happened yet: the page reads "No events yet." in place of the table. With no warning beside it, the page works and the list is empty.

### `refresh`

Asks for the list again every 5 seconds, so a new event shows within 15 seconds with no reload.

For the reader.

#### Failure modes

- When the server does not answer: the page warns "Can't reach the server. Retrying every 5 seconds." and keeps its rows.
- When the list refuses the reader's proof, as after a change of key: the page gives the same warning and keeps its rows.
- When the server answers again: the warning leaves and the rows are current.
- When the switch cannot be read: the page says "Details unavailable: the flag service can't be reached." and keeps its rows.

## Never knows

The Events Page draws the list and keeps it current. It never knows which events are the newest. That belongs to the [Event List](event-list.md).
