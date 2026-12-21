# Event

An event is one thing that happened in another program, told in that program's own words.

A reader meets an event as one row and reads it to learn what happened, where and when. The program that sent it chose its type, its source and its detail. Event Viewer adds only the moment it arrived. This page covers what an event holds.

## Feature

An event never changes once it is kept, so two readers who compare a row see the same words.

```text
id        given by the bus, the same each time the message comes
type      what happened, such as OrderPlaced
source    the program it happened in, such as com.example.orders
stored    the moment it arrived, in universal time
detail    what the program says of it, as named values
```

A message with no id, no source, no type or no named values in its detail is no event.

## Never knows

An event says what happened and never what it means. It never knows who may read its detail. That belongs to the [Detail Switch](detail-switch.md).
