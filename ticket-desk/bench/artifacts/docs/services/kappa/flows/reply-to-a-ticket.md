---
type: flow
slug: reply-to-a-ticket
title: Reply to a ticket
---
# Reply to a ticket

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To my tickets](../gui/screens/home.md#to-my-tickets)
  - [Open the newest ticket](../gui/screens/ticket-list.md#open-the-newest-ticket)
  - [Open for replies](../gui/screens/ticket-detail.md#open-for-replies)
  - [Send the reply](../gui/screens/ticket-detail.md#send-the-reply)
  - [Open for replies](../gui/screens/ticket-detail.md#open-for-replies)
  - [Back to my tickets](../gui/screens/ticket-detail.md#back-to-my-tickets)
  - [Open the newest ticket](../gui/screens/ticket-list.md#open-the-newest-ticket)
  - [Open for replies](../gui/screens/ticket-detail.md#open-for-replies)
- fixture: signed-in-customer
- fixture: customer-with-ticket
- end: the reply is still on the ticket when Dana opens it again
- verify: visible(locator="../gui/screens/ticket-detail.md#own-comment", text="Still jams @customer-with-ticket.stamp")

The customer opens the fresh ticket, writes a reply and sends it. The reply shows as the
customer's own comment, marked "You". Leaving the ticket and opening it again reads it from the
gateway, so the comment proves the gateway kept it.
