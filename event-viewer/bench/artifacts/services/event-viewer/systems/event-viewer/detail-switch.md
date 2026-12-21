# Detail Switch

The Detail Switch decides, for each reader, whether they see what an event says.

The detail of an event can name a customer's order, so the company opens it to some readers and not to others. An operator turns the switch for one reader, and that reader's page follows. This page covers what the switch changes.

## Contract

There is one switch, off for everybody until an operator turns it on. The operator turns it on or off for one reader in the company's flag service. A reader asks an operator for it and has no control of their own.

### `show-event-detail`

Adds the column Detail to the [Events Page](events-page.md) of one reader, with what each event says.

For the reader.

While it is on, each row ends with the detail of its event. The detail of an order names the number of the order. While it is off, the page has no such column and the server sends no detail. The open page follows a change within 15 seconds, with no reload.

#### Failure modes

- When the switch cannot be read: it counts as off, and the reader is told that details are unavailable.

## Never knows

The Detail Switch opens the detail to one reader at a time. It never knows who that reader is. That belongs to [Sign In](sign-in.md).
