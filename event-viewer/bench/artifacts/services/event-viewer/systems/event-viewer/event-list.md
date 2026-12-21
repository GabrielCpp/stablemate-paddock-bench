# Event List

The Event List holds what happened and answers with the 20 newest events, the newest first.

A reader and an operator ask for the same list, one from a page and the other from a terminal. Both want the last thing that happened, so it always comes first. Older events stay kept and are not shown. This page covers the one question the list answers.

## Contract

Whoever asks gets one answer, and nothing in the question changes the order or the number.

### `newest`

Gives the 20 newest [events](event.md), so a person sees at a glance what happened last.

For the reader.

Returns the events in the order they arrived, the last one first. Each event is there once. When more than 20 are kept, the older ones are left out. When none is kept, the answer is an empty list.

#### Failure modes

- When the person has no proof of who they are: they get no event, and are told they are not signed in.
- When the events cannot be read: they are told so, and never get an empty list in its place.
- When the switch cannot be read: they get the events with no detail, and are told that details are unavailable.

## Never knows

The Event List gives the newest events in one order. It never knows how they are drawn. That belongs to the [Events Page](events-page.md).
