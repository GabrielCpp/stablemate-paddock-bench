---
type: flow
slug: reopen-a-resolved-ticket
title: Reopen a resolved ticket
---
# Reopen a resolved ticket

Alex resolved one of Dana's tickets, and the problem is back. Dana opens the ticket by its
address, reopens it and, after reloading the page, finds it open again.

- steps:
  - [Home for Dana](../gui/screens/home.md#dana-loaded)
  - [open-ticket-to-reopen](../gui/screens/ticket.md#open-ticket-to-reopen)
  - [Ticket resolved](../gui/screens/ticket.md#resolved)
  - [Reopen the ticket](../gui/screens/ticket.md#reopen-the-ticket)
  - [open-ticket-to-reopen](../gui/screens/ticket.md#open-ticket-to-reopen)
  - [Ticket open](../gui/screens/ticket.md#open)
- fixture: signed-in-dana
- fixture: dana-ticket-to-reopen
- end: after the reload, the ticket is no longer resolved and offers no reopen button
- verify: hidden(locator="../gui/screens/ticket.md#reopen-button")
- verify: visible(locator="../gui/screens/ticket.md#status-badge", text="Open")
