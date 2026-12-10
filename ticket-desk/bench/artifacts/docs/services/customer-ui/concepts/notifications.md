---
type: concept
slug: notifications
title: Notifications
---
# Notifications

The desk tells a customer about their tickets and devices. The [Inbox](../gui/screens/inbox.md)
keeps every notification, the header counts the unread ones, and
[Settings](../gui/screens/settings.md) chooses, for each kind, the channels it goes out on:
Push, Text and Inbox.

The kinds, in the order Settings lists them:

| Kind | Settings row |
| --- | --- |
| `ticket.assigned` | A ticket is assigned |
| `ticket.status` | A ticket changes status |
| `ticket.comment` | A ticket gets a comment |
| `ticket.mention` | Someone mentions you |
| `sla.breach_warning` | A deadline is close |
| `sla.breached` | A deadline is missed |
| `asset.assigned` | A device is assigned to you |
| `report.ready` | A report is ready |

## The live stream

Every page opens `GET /api/notifications/stream`, a server-sent event stream of the customer's
new notifications. Each event is one line, `data: ` followed by JSON, and a blank line:

```
data: {"id":"<id>","kind":"ticket.comment","title":"<title>","body":"<text>","ticketId":"<ticket id>"}
```

A comment line, `:`, keeps the stream alive. When an event arrives, the page shows its title in
a toast at the bottom for six seconds and reloads the unread count. Moving to another page
clears the toast.
