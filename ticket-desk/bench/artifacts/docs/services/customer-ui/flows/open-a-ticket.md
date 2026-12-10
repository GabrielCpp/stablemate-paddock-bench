---
type: flow
slug: open-a-ticket
title: Open a ticket
---
# Open a ticket

Dana opens a new ticket with a title nobody used yet and a log file, then finds both on the
ticket's page.

- steps:
  - [New ticket blank form](../gui/screens/new-ticket.md#blank-form)
  - [type-fresh-title](../gui/screens/new-ticket.md#type-fresh-title)
  - [Attach the router log](../gui/screens/new-ticket.md#attach-the-router-log)
  - [Open the ticket](../gui/screens/new-ticket.md#open-the-ticket)
  - [Ticket open](../gui/screens/ticket.md#open)
- fixture: signed-in-dana
- fixture: fresh-ticket-title
- end: the ticket's page shows the new title and lists the attached file
- verify: title(equals="@fresh-ticket-title.title")
- verify: visible(locator="../gui/screens/ticket.md#attachments-heading", text="Attachments")
- verify: visible(locator="../gui/screens/ticket.md#page-body", text="router-log.txt 25 B")
