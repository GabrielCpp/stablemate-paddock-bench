---
type: flow
slug: read-a-notification
title: Read a notification
---
# Read a notification

Dana sees one unread notification on Home, opens the inbox, marks it read and goes back Home,
where nothing is left unread.

- steps:
  - [Home one unread](../gui/screens/home.md#one-unread)
  - [To inbox](../gui/screens/home.md#to-inbox)
  - [Inbox unread](../gui/screens/inbox.md#unread)
  - [Mark the notification read](../gui/screens/inbox.md#mark-the-notification-read)
  - [Inbox all read](../gui/screens/inbox.md#all-read)
  - [Back home](../gui/screens/inbox.md#back-home)
  - [Home caught up](../gui/screens/home.md#caught-up)
- fixture: one-unread-notification
- end: Home counts no unread notification
- verify: visible(locator="../gui/screens/home.md#unread-link", text="0 unread notifications")
