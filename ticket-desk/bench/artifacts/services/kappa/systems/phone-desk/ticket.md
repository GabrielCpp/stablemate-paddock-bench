# Ticket

The Ticket is one request for help, with its status, its deadlines and its replies.

A customer follows their tickets from a list and opens one to read it. They reply when an agent asks a question. They reopen a resolved ticket that is not fixed. This page covers the list, one ticket, the reply and the reopening.

## Lifecycle

The customer sees these statuses. IT support moves a ticket forward.

```mermaid
stateDiagram-v2
    [*] --> received: file
    received --> looked_at: agent
    looked_at --> in_progress: agent
    in_progress --> waiting: agent asks
    waiting --> in_progress: customer replies
    in_progress --> resolved: agent
    resolved --> received: customer reopens
    resolved --> closed: time passes
```

## Contract

The customer reads, replies and reopens.

### `list_tickets(order)`

Shows the customer's tickets as cards under **My tickets**, the last changed first.

For the customer.

- `order`: newest first or oldest first, chosen with the sort button and kept while the app runs.

Returns one card per ticket with its title, status, number, category, time and resolution deadline. A customer with none is told they have no tickets yet.

#### Failure modes

- When the list cannot be loaded: it says it could not load, with the reason and a **Retry** button.

### `open_ticket(ticket)`

Shows one ticket in full.

For the customer.

- `ticket`: the card, banner or news entry tapped.

Returns the title, status, category, number, agent, description, resolution deadline, devices, attachments and comments. A breached deadline is marked past due, and a paused one says so. The customer's own comments are marked **You**. No internal comment is shown, and no first response deadline.

#### Failure modes

- When the ticket cannot be loaded: it says it could not load, with the reason and a **Retry** button.
- When it has no agent: it says it is not assigned yet.

### `reply(ticket, text)`

Adds the customer's comment to the ticket. A ticket that was Waiting for you goes back to In progress.

For the customer.

- `ticket`: the open ticket.
- `text`: what the customer says. The send button stays off while it is blank.

Returns the comment marked **You** at the end of the comments, and the status as it now is. A closed or cancelled ticket offers no reply box.

#### Failure modes

- When the reply is not sent: the words stay in the box and the customer is told something went wrong.

### `reopen(ticket)`

Asks IT to take a resolved ticket up again.

For the customer.

- `ticket`: a ticket that is Resolved.

Returns the ticket as Received, with no reopen button.

#### Failure modes

- When too long has passed since it was resolved, or it has closed: it stays as it was and the customer is told something went wrong.

### `open_attachment(attachment)`

Opens a file of the ticket outside the app.

For the customer.

- `attachment`: a file of the ticket that was found clean.

Returns the file in another program of the phone.

#### Failure modes

- When the file is still being scanned or was blocked: it says so and does not open.
- When the file cannot be fetched: the customer is told something went wrong.

## Lexicon

- **My tickets**: the list of the customer's tickets.
- **Comment**: words added to a ticket by the customer or an agent.
- **Deadline**: the time by which IT means to resolve a ticket.
- **Waiting for you**: the status of a ticket that needs an answer from the customer.
- **You**: the mark on the customer's own comment.

## Never knows

The Ticket shows where one request stands and takes the customer's words. It never knows who is told about a change. That belongs to IT support and the [Inbox](inbox.md).
