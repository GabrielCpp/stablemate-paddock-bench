---
type: concept
slug: dispatch
title: Dispatch
---
# Dispatch

The dispatcher is the half of the service that writes [notifications](notification.md). It runs
from the same binary as `handle dispatch` and reads events from the `zeta-notifications` SQS
queue, which the event bus fills. For each event it works out who should hear about it, writes
one notification per person and delivers it. A request through
[SendNotification](../grpc/send-notification.md) is one of those events. The others come from
the ticket, SLA, asset and reporting services.

## Who hears about an event

| event | recipients | kind | title |
| --- | --- | --- | --- |
| `notification.requested` | each distinct non-empty login in the request, except the calling service | as requested | as requested |
| `ticket.changed`, a new ticket | the customer, the assignee and the watchers | `ticket.status` | `<ticket> was opened` |
| `ticket.changed`, a new assignee | the new assignee | `ticket.assigned` | `<ticket> was assigned to you` |
| `ticket.changed`, a new status | the customer, the assignee and the watchers | `ticket.status` | `<ticket> is now <status>` |
| `ticket.changed`, a comment | each person mentioned, then the customer, the assignee and the watchers | `ticket.mention`, else `ticket.comment` | `You were mentioned on <ticket>`, else `New comment on <ticket>` |
| `sla.breach_warning` | the team's lead and the ticket's assignee | `sla.breach_warning` | `<ticket> <timer> timer is about to breach` |
| `sla.breached` | the team's lead and the ticket's assignee | `sla.breached` | `<ticket> <timer> timer breached` |
| `asset.changed`, a new holder | the new holder | `asset.assigned` | `<asset> was assigned to you` |
| `report.ready` | each listed recipient | `report.ready` | `Report <report> is ready` |

A ticket event never notifies the person who caused it, and one person gets one notification per
event, the first that applies: a mention wins over a comment, an assignment over a status change.
An internal comment reaches only staff, meaning agents and admins. The body is the ticket title,
the comment, the SLA ticket title, the asset name or the report kind. An event of any other type,
or one whose detail does not decode, notifies nobody.

## Which channels it picks

The dispatcher asks the user service for the person and their preferences for the kind.
A person the user service does not know gets no notification.

- `in_app` always. Writing the notification is the in-app delivery.
- `push` when the person wants push for the kind and has at least one registered
  [device](device.md). The push provider gets one `POST /send` per device, with the token, the
  platform, the title, the body and a `data` map of the kind, the ticket id, the asset id and the
  notification id.
- `sms` when the person wants SMS for the kind and has a phone number. The messaging provider
  gets one `POST /Messages` form with `To` and `Body`. The body is `<title>: <body>`, or the title
  alone when the body is empty.

A kind with no preference wants neither push nor SMS. The user service's defaults give everyone
push for every kind it knows, and give customers SMS for the `ticket.` kinds.

The dispatcher writes the notification before it calls any provider, and a notification that
already exists ends the delivery there. A provider that fails is logged and skipped. Then the
dispatcher publishes `notification.sent` with the channels that went through.
