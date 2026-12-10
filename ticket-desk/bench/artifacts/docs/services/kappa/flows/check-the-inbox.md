---
type: flow
slug: check-the-inbox
title: Check the inbox
---
# Check the inbox

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To the inbox](../gui/screens/home.md#to-the-inbox)
  - [Inbox empty](../gui/screens/inbox.md#empty)
- fixture: signed-in-customer
- end: the inbox says Dana is caught up
- verify: visible(locator="../gui/screens/inbox.md#caught-up-note", text="You are all caught up.")
