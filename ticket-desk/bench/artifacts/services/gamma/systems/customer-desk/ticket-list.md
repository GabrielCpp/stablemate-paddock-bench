# Ticket List

The Ticket List shows every ticket of a customer and lets them keep one status.

A customer looks here to find a request or to see whether anything moved. The Home page shows the short form of it, the open ones only. This page covers both views and the filter.

## Feature

Each card shows the same facts in both views, so a customer recognizes a ticket anywhere.

```text
id and title
priority and status
category
the agent's name, or "unassigned"
```

A card opens its [Ticket](ticket.md). The list holds the hundred tickets the customer touched last. A ticket is open while its status is Open, Triaged, In progress or Pending customer.

## Contract

The customer reads two views and narrows one of them.

### `home`

Shows the open tickets on the Home page, with a count such as "1 open ticket" or "2 open tickets".

For the customer.

Returns the cards, or "Nothing is open. Tell us when something breaks." when none is open.

#### Failure modes

- When the ticket service is down: an error page shows in place of Home.

### `all_tickets`

Shows every ticket under "My tickets": those not Closed or Cancelled first, then the rest, newest activity first in each.

For the customer.

#### Failure modes

- When the ticket service is down: an error page shows in place of the list.

### `filter(status)`

Keeps only the tickets of one status.

For the customer.

- `status`: one of the seven labels, or "Any status", which is the start.

Returns the list again. The choice stays in the address, so a reload keeps it.

#### Failure modes

- When no ticket has the status: the page reads "No tickets match."
- When the address names no status: the page shows every ticket.

## Never knows

The Ticket List shows which tickets a customer has and narrows them by status. It never knows what was said on one. That belongs to the [Ticket](ticket.md).
