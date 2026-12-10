---
type: concept
slug: notification-kinds
title: Notification kinds
---
# Notification kinds

[Settings](../gui/screens/settings.md) lists these kinds, in this order, each with its own Push
and Text preference:

| kind | label |
| --- | --- |
| `ticket.assigned` | Ticket assigned |
| `ticket.status` | Ticket status changes |
| `ticket.comment` | New comments |
| `ticket.mention` | Mentions |
| `sla.breach_warning` | Deadline warnings |
| `sla.breached` | Missed deadlines |
| `asset.assigned` | Device assigned |
| `report.ready` | Reports |

Any other kind reads "Other updates". In-app delivery is always on for every kind, and the
[Inbox](../gui/screens/inbox.md) shows what was delivered in app.
