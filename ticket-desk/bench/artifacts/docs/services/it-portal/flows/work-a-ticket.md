---
type: flow
slug: work-a-ticket
title: Work a ticket
---
# Work a ticket

An agent takes a new ticket, starts on it and leaves a note for the other agents. The moves
follow the [ticket lifecycle](../concepts/ticket-lifecycle.md).

- fixture: portal-ticket
- start: an agent may read a ticket's conversation
- verify: visible(locator="../gui/screens/ticket.md#conversation-heading")
- steps:
  - [Open the ticket](../gui/screens/ticket.md#open-the-portal-ticket)
  - [Ticket loaded](../gui/screens/ticket.md#loaded)
  - [Assign to me](../gui/screens/ticket.md#assign-to-me-click)
  - [Ticket loaded](../gui/screens/ticket.md#loaded)
  - [Move to In progress](../gui/screens/ticket.md#move-to-in-progress)
  - [Ticket loaded](../gui/screens/ticket.md#loaded)
  - [Add an internal comment](../gui/screens/ticket.md#add-an-internal-comment)
  - [Ticket loaded](../gui/screens/ticket.md#loaded)
- end: the reloaded ticket carries the internal comment in its conversation
- verify: visible(locator="../gui/screens/ticket.md#comment-thread", text="Checked the cable")
