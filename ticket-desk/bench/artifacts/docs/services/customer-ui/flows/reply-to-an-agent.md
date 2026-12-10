---
type: flow
slug: reply-to-an-agent
title: Reply to an agent
---
# Reply to an agent

Alex has answered one of Dana's tickets. Dana opens it by its address, replies,
and finds the reply in the conversation after reloading the page.

- steps:
  - [Home for Dana](../gui/screens/home.md#dana-loaded)
  - [open-ticket-to-answer](../gui/screens/ticket.md#open-ticket-to-answer)
  - [Ticket open](../gui/screens/ticket.md#open)
  - [type-answer](../gui/screens/ticket.md#type-answer)
  - [Send the reply](../gui/screens/ticket.md#send-the-reply)
  - [open-ticket-to-answer](../gui/screens/ticket.md#open-ticket-to-answer)
  - [Ticket open](../gui/screens/ticket.md#open)
- fixture: signed-in-dana
- fixture: dana-ticket-to-answer
- end: after the reload, the conversation holds Dana's reply as Dana's own comment
- verify: visible(locator="../gui/screens/ticket.md#own-comment", text="Thanks, the headset works now")
