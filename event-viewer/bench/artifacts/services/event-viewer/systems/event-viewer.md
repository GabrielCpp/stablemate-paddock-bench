# Event Viewer

Event Viewer shows the people of a company what happened in its other programs, as one list of events with the newest first.

A reader opens it to learn whether something happened, such as an order that a customer asks about. An operator uses it from a terminal to check that events still arrive. Other programs publish the events on a bus and know nothing of the list. This page covers the parts, the interfaces between them, the path of one event, the invariants and what lies outside.

```mermaid
flowchart LR
    program(["Another program"])
    reader(["Reader"])
    operator(["Operator"])
    delivery["Delivery"]
    event["Event"]
    list["Event List"]
    page["Events Page"]
    command["Evctl"]
    signin["Sign In"]
    switch["Detail Switch"]

    program -- "1 message" --> delivery
    delivery -- "2 event" --> event
    delivery -- "3 event" --> list
    reader -- "4 visit" --> page
    page -- "5 reader" --> signin
    page -- "6 request" --> list
    list -- "7 reader" --> switch
    operator -- "8 command" --> command
    command -- "9 request" --> list
    command -- "10 new key" --> signin
```

## Parts

Seven parts take an event from the bus to the eyes of a reader.

- [Event](event-viewer/event.md): one thing that happened in another program.
- [Delivery](event-viewer/delivery.md): how an event reaches the list from the bus.
- [Event List](event-viewer/event-list.md): the newest events, in one order for everybody.
- [Events Page](event-viewer/events-page.md): the list in a browser, kept up to date by itself.
- [Sign In](event-viewer/sign-in.md): who may read the list.
- [Detail Switch](event-viewer/detail-switch.md): which readers see what an event says.
- [Evctl](event-viewer/evctl.md): the list and the bus from a terminal.

## Interfaces

Each row is one arrow of the diagram. The page it links states the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | another program to delivery | the id, the source, the type and the detail | one message on the bus | [Delivery](event-viewer/delivery.md) |
| 2 | delivery to event | the message to check | an event, or a refusal | [Event](event-viewer/event.md) |
| 3 | delivery to event list | a checked event | one write per event | [Event List](event-viewer/event-list.md) |
| 4 | reader to events page | a visit | one page in a browser | [Events Page](event-viewer/events-page.md) |
| 5 | events page to sign in | a reader with no proof | a visit to the company's sign-in page and back | [Sign In](event-viewer/sign-in.md) |
| 6 | events page to event list | the proof of the reader | one request every 5 seconds | [Event List](event-viewer/event-list.md) |
| 7 | event list to detail switch | the email of the reader | one question per request | [Detail Switch](event-viewer/detail-switch.md) |
| 8 | operator to evctl | a command | one line in a terminal | [Evctl](event-viewer/evctl.md) |
| 9 | evctl to event list | the proof of the operator | one request per command | [Event List](event-viewer/event-list.md) |
| 10 | evctl to sign in | the operator's own secret | two changes of key per command | [Sign In](event-viewer/sign-in.md) |

## How it works

Every event takes the same path, whichever program sent it.

1. A program publishes a message on the bus, and [Delivery](event-viewer/delivery.md) receives it.
2. Delivery checks the message and makes one [Event](event-viewer/event.md) of it.
3. The [Event List](event-viewer/event-list.md) keeps the event with the moment it arrived.
4. A reader opens the [Events Page](event-viewer/events-page.md), and [Sign In](event-viewer/sign-in.md) says who they are.
5. The page asks for the list every 5 seconds and shows the answer.
6. The [Detail Switch](event-viewer/detail-switch.md) adds what each event says for the readers who may see it.

The table maps each use case of the two manuals to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](event-viewer/manuals/events-page.md#u1-see-what-happened-last) see what happened last | the list is read, newest first | [Event List](event-viewer/event-list.md) |
| [U2](event-viewer/manuals/events-page.md#u2-watch-an-order-arrive) watch an order arrive | the page asks again by itself | [Events Page](event-viewer/events-page.md) |
| [U3](event-viewer/manuals/events-page.md#u3-read-what-an-event-says) read what an event says | the switch is read for one reader | [Detail Switch](event-viewer/detail-switch.md) |
| [U4](event-viewer/manuals/events-page.md#u4-come-in-for-the-first-time) come in for the first time | the reader proves who they are | [Sign In](event-viewer/sign-in.md) |
| [U5](event-viewer/manuals/events-page.md#u5-open-the-page-before-anything-happened) open an empty list | the list holds nothing | [Events Page](event-viewer/events-page.md) |
| [U6](event-viewer/manuals/events-page.md#u6-count-an-event-that-was-sent-twice) an event sent twice | the second message is dropped | [Delivery](event-viewer/delivery.md) |
| [U7](event-viewer/manuals/events-page.md#u7-look-after-a-busy-hour) look after a busy hour | the list is cut at 20 | [Event List](event-viewer/event-list.md) |
| [U8](event-viewer/manuals/events-page.md#u8-keep-reading-while-the-server-is-down) the server is down | the page keeps what it has | [Events Page](event-viewer/events-page.md) |
| [U1](event-viewer/manuals/evctl.md#u1-check-the-whole-path) check the whole path | an order is sent, then read | [Evctl](event-viewer/evctl.md) |
| [U2](event-viewer/manuals/evctl.md#u2-list-one-type-of-event) list one type | the list is read and filtered | [Evctl](event-viewer/evctl.md) |
| [U3](event-viewer/manuals/evctl.md#u3-replace-the-key-that-signs-readers-in) replace the key | the key changes twice | [Sign In](event-viewer/sign-in.md) |
| [U4](event-viewer/manuals/evctl.md#u4-correct-a-command-typed-wrong) a command typed wrong | nothing is sent | [Evctl](event-viewer/evctl.md) |

## Invariants

These hold whatever the parts are built from. Each one has the page that owns it.

- An event is in the list once, however often its message comes. [Delivery](event-viewer/delivery.md) owns it.
- The page and the terminal show the same events in the same order. [Event List](event-viewer/event-list.md) owns it.
- Nobody reads the list without a proof of who they are. [Sign In](event-viewer/sign-in.md) owns it.
- The words of an event never leave the server for a reader whose switch is off. [Detail Switch](event-viewer/detail-switch.md) owns it.

## Outside

- **Bus**: where the programs of the company publish what happened.
- **Reader**: a person of the company who opens the page.
- **Operator**: a person who keeps Event Viewer running and works in a terminal.

## Never knows

Event Viewer shows what happened, newest first, to the people allowed to read it. It never knows why a program published an event or what the reader does next. That belongs to the program and to the reader.
