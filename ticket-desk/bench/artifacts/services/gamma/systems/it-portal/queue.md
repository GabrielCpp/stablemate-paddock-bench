# Queue

The Queue is the first page and lists the tickets that wait, with those near a deadline named first.

An agent picks the next ticket here. The page shows how many tickets there are and how old the oldest open one is. It also keeps the views an agent uses often. This page covers reading the list, finding a ticket, saving a view and taking a ticket.

## Feature

The page shows a count, a strip of tickets at risk, filters, saved views and the table.

The strip "At risk" names each ticket whose deadline ends within two business hours, or has passed. Each row of the table shows the ticket, title, status, priority, deadline, assignee and age. A row with no assignee carries the button "Take it". A short message names a new notice for six seconds.

A request for the list carries these choices.

```text
status     the statuses to show
category   one category, or any
priority   one priority, or any
assignee   anyone, the agent or nobody
sort       the order of the rows
words      the text to search
name       the name of a saved view
ticket     the row the agent takes
```

## Contract

The list holds at most 100 tickets, last updated first unless the agent asks otherwise.

### `list`

Shows the tickets that match the filters, so an agent sees what waits.

For the agent.

- `status`: none, one or several statuses.
- `category`, `priority`: one value, or any.
- `assignee`: anyone, the agent, or nobody.
- `sort`: last updated, created, priority or deadline, newest or oldest first.

Returns the matching tickets. With none, it reads "The queue is empty."

#### Failure modes

- When the tickets cannot be read: an error page shows a number and the reason.
- When the deadlines at risk cannot be read: the strip is left out and the table stays.
- When the counts cannot be read: the count and oldest age are left out.

### `search`

Finds tickets by their number, title, description or tag, so an agent reaches one quickly.

For the agent.

- `words`: the text to look for.

Returns the matching tickets, a number match first and then a title match. While words are given, the other filters do not narrow the list, except "Unassigned".

#### Failure modes

- When nothing matches: the table reads "The queue is empty."

### `save_view`

Keeps the filters and order of the page under a name, so the agent returns to them in one click.

For the agent.

- `name`: the name of the view.

Returns a link with that name under "Saved views". A name used before replaces the old view. A browser keeps at most 20 views, and another browser has none of them. The x beside a view removes it.

#### Failure modes

- When the name is blank: nothing is saved.
- When the browser keeps no readable views: the page reads "None yet."

### `take`

Gives an unassigned ticket to the agent from its row, so two agents do not work it.

For the agent.

- `ticket`: the row.

Returns "Assigned to you." The ticket goes to the agent's team, and an "Open" ticket becomes "Triaged".

#### Failure modes

- When another person changed the ticket first: the page shows the refusal, and the agent tries again.

## Never knows

The Queue lists tickets and keeps views of them. It never knows how a ticket is solved. That belongs to [Ticket Work](ticket-work.md).
