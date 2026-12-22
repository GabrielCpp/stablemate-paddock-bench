# Evctl

Evctl lets an operator read the list, send a test order and replace the sign-in key from a terminal.

An operator reaches for it when a reader says that nothing arrives. It takes the browser out of the question, so what fails is easier to find. Each command does one thing and ends. This page covers the three commands.

## Contract

Each command prints its result and succeeds, or prints one line that says what went wrong and fails. A command name it does not know fails with a line that names it and lists the three it knows. The terminal holds the operator's own proof, which the company's sign-in service gives them as a line of text when they ask it with their email and password. They put it in the terminal's setting `EVCTL_TOKEN`, and the next command reads it.

### `list [--type TYPE]`

Prints the [Event List](event-list.md), one line per event with its id, its type and its source, the newest first.

For the operator.

- `--type TYPE`: print only the events of this type among the 20 newest. Left out, every one of them.

#### Failure modes

- When the operator has no proof: it prints no event and says the list refused them.
- When the list does not answer: it says so and prints no event.

### `send --order ID`

Publishes one order on the bus, as the order program does, so the operator can watch it arrive.

For the operator.

- `--order ID`: the number of the order, kept in the detail of the event.

Returns the id of the event. `list` prints the same id within 15 seconds. An id that is not there by then did not arrive, so the path is broken.

#### Failure modes

- When the order is left out: it prints how to use the command, fails and sends nothing.

### `new-key`

Replaces the key of [Sign In](sign-in.md) and prints the name of the new one. The proof in the terminal stops working too, so the operator asks the sign-in service for a new one and puts it in `EVCTL_TOKEN`.

For the operator.

## Never knows

Evctl reads the list and tests the path from a terminal. It never knows how an event is kept. That belongs to [Delivery](delivery.md).
