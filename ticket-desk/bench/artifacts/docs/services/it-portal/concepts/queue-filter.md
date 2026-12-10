---
type: concept
slug: queue-filter
title: Queue filter
---
# Queue filter

The queue's selection lives in the address of the [queue](../gui/screens/queue.md), so a link or
a [saved view](saved-views.md) reproduces it exactly. The page reads the address on every load
and falls back to a default for every value it does not know.

- code: `repo://gamma/apps/it-portal/src/lib/queue.ts::parseQueueFilter` @dfe1243ee802

## How the address is read

| parameter | read as | default |
| --- | --- | --- |
| `q` | trimmed text | empty, which lists instead of searching |
| `status` | each repeat a status number 1 to 7, unknown ones dropped | every status |
| `category` | category number 1 to 5 | any category |
| `priority` | priority number 1 low to 4 critical | any priority |
| `assignee` | `me` the signed-in agent, `none` nobody, any other value a user id | anyone |
| `team` | a team id | any team |
| `sort` | 1 created, 2 last updated, 3 priority, 4 SLA due | 2, last updated |
| `order` | `asc` oldest first, anything else newest first | newest first |

## Search and list

When `q` holds text the queue asks the ticket service to search for it and ignores the other
filters. Otherwise it lists with every filter. Either way it takes at most 100 tickets.
`assignee=none` keeps only the tickets with no assignee, whichever way they were fetched.

## Beside the list

The page also shows the tickets whose SLA deadline falls within the next 120 minutes as chips,
`<ticket id> <timer> <n> left` or `overdue` once the deadline passed, and the queue summary. A
backend that does not answer either leaves that strip out and the list still loads.
