---
type: flow
slug: cancel-a-ticket
title: Cancel a ticket
---
# Cancel a ticket

An agent cancels a ticket raised by mistake, giving the reason.

- fixture: portal-ticket
- start: an agent may read a ticket's history
- verify: visible(locator="../gui/screens/ticket.md#history-heading")
- steps:
  - [Open the ticket](../gui/screens/ticket.md#open-the-portal-ticket)
  - [Ticket loaded](../gui/screens/ticket.md#loaded)
  - [Cancel ticket](../gui/screens/ticket.md#cancel-the-ticket)
  - [Ticket cancelled](../gui/screens/ticket.md#cancelled)
- end: the reloaded ticket reads Cancelled
- verify: visible(locator="../gui/screens/ticket.md#status-badge", text="Cancelled")
