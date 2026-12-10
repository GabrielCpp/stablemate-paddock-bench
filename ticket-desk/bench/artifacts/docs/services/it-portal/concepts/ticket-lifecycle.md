---
type: concept
slug: ticket-lifecycle
title: Ticket lifecycle
---
# Ticket lifecycle

The statuses a ticket moves through and what the [ticket page](../gui/screens/ticket.md) lets an
agent do in each. The ticket service enforces the moves. The page offers only the moves the
service allows next, so an agent never picks one the service would refuse.

## Statuses and moves

| status | number | Move to offers |
| --- | --- | --- |
| Open | 1 | Triaged, In progress |
| Triaged | 2 | In progress, Pending customer |
| In progress | 3 | Pending customer, Resolved |
| Pending customer | 4 | In progress, Resolved |
| Resolved | 5 | Closed |
| Closed | 6 | nothing |
| Cancelled | 7 | nothing |

Cancel ticket is offered in every status but Closed and Cancelled, with an optional reason.

## Closed and cancelled tickets

Closed and Cancelled are terminal. A terminal ticket shows no Work the ticket section and no
comment form, and its conversation, links, watchers and history stay readable.

## Every act and its answer

| act | refused when | answer |
| --- | --- | --- |
| Assign to me | never by the page | `Assigned to you.` |
| Assign | no agent chosen: `Choose who takes the ticket.` | `Assignment saved.` |
| Move | no status chosen: `Choose the next status.` | `Status updated.` |
| Cancel ticket | never by the page | `Ticket cancelled.` |
| Add comment | blank comment: `Write a comment first.` | `Comment added.` |
| Link a device | none chosen: `Choose a device.` | `Device linked.` |
| Unlink | never by the page | `Device unlinked.` |
| Link an article | none chosen: `Choose an article.` | `Article linked.` |
| Watch | nobody chosen: `Choose who should watch.` | `Watcher added.` |
| Remove a watcher | never by the page | `Watcher removed.` |

A refusal from the ticket service shows its own message instead, with the status the service's
code maps to. Assigning to another agent also moves the ticket to that agent's team.
