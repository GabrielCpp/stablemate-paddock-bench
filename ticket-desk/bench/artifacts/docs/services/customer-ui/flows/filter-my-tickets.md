---
type: flow
slug: filter-my-tickets
title: Filter my tickets
---
# Filter my tickets

Casey goes from Home to My tickets and narrows the list to the tickets an agent has triaged.

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To my tickets](../gui/screens/home.md#to-my-tickets)
  - [My tickets loaded](../gui/screens/my-tickets.md#loaded)
  - [Filter](../gui/screens/my-tickets.md#filter)
  - [My tickets loaded](../gui/screens/my-tickets.md#loaded)
- fixture: signed-in-casey
- end: the address holds the triaged status and the list holds Casey's one triaged ticket
- verify: url(equals="/tickets?status=2")
- verify: visible(locator="../gui/screens/my-tickets.md#ticket-list", text="TD-3 VPN drops every hour")
- verify: hidden(locator="../gui/screens/my-tickets.md#pending-ticket-card")
