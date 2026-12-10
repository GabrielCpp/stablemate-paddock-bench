---
type: flow
slug: take-a-ticket
title: Take a ticket from the queue
---
# Take a ticket from the queue

An agent finds a ticket nobody holds and takes it from the queue without opening it.

- fixture: portal-agent
- fixture: portal-ticket
- start: an agent may search the queue
- verify: visible(locator="../gui/screens/queue.md#search-tickets")
- steps:
  - [Queue loaded](../gui/screens/queue.md#loaded)
  - [Take it](../gui/screens/queue.md#take-a-ticket)
  - [Queue loaded](../gui/screens/queue.md#loaded)
- end: the reloaded queue names the agent in the ticket's Assignee column
- verify: visible(locator="../gui/screens/queue.md#queue-table", text="Alex")
