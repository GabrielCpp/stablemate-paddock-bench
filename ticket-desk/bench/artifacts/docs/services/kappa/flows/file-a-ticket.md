---
type: flow
slug: file-a-ticket
title: File a ticket
---
# File a ticket

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To my tickets](../gui/screens/home.md#to-my-tickets)
  - [To a new ticket](../gui/screens/ticket-list.md#to-a-new-ticket)
  - [File a printer ticket](../gui/screens/new-ticket.md#file-a-printer-ticket)
  - [Back to my tickets](../gui/screens/ticket-detail.md#back-to-my-tickets)
- fixture: signed-in-customer
- end: the new ticket heads My tickets, under the title Dana typed and the default category
- verify: visible(locator="../gui/screens/ticket-list.md#ticket-card", text="Printer jams @signed-in-customer.stamp, Received, Software")

The customer opens the Tickets tab, taps "New ticket", fills the title and the description and
taps "Open ticket". The new ticket opens at once. Back returns to the list, which the app reloaded
after the submit, so the ticket is there with its gateway status label "Received".
