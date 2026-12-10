---
type: concept
slug: notification
title: Notification
---
# Notification

A notification is one notice in one person's inbox: a ticket that changed, a timer about to
breach, a report that is ready, or whatever a service asked to say with
[SendNotification](../grpc/send-notification.md). Only the [dispatcher](dispatch.md) writes one.
A person reads theirs with [ListNotifications](../grpc/list-notifications.md),
[ListUnread](../grpc/list-unread.md) and [StreamNotifications](../grpc/stream-notifications.md),
and changes nothing on it but the read flag, with [MarkRead](../grpc/mark-read.md) and
[MarkAllRead](../grpc/mark-all-read.md). Nothing deletes a notification.

## What a notification holds

| field | what it holds |
| --- | --- |
| `id` | 32 lower-case hex digits: the first 16 bytes of the SHA-256 of `<event id>\|<recipient login>`, in hex |
| `recipient_id` | the login of the person whose inbox holds it |
| `kind` | what the notice is about, such as `ticket.comment` or `report.ready` |
| `title` | the one-line notice |
| `body` | the longer text, or empty |
| `ticket_id` | the ticket it is about, or empty |
| `asset_id` | the asset it is about, or empty |
| `channels` | the deliveries the dispatcher picked, in the order `in_app`, `push`, `sms`. `in_app` is always first |
| `read` | false until the person marks it read |
| `created_at` | the time of the event that caused it, in UTC |

The id depends only on the event and the recipient. So one event never makes two notifications
for one person, however often the dispatcher sees it. `channels` records what the dispatcher
picked when it wrote the notification, not what the providers accepted.

## How a reply spells it

The server answers in protobuf. Read through grpcurl, a reply spells each field in lower camel
case and leaves out every field that holds its default: an empty string, an empty list, `false`
or 0. An unread notification about no ticket therefore reads:

```json
{
  "id": "3f1c0e3b8a1d4c2e9f6b7a5d4c3b2a19",
  "recipientId": "admin",
  "kind": "report.ready",
  "title": "Report ready 1761480000000000000-2",
  "channels": ["in_app"],
  "createdAt": "2026-10-26T10:00:00.123Z"
}
```

## Where it is stored

Notifications live in the `notifications` DynamoDB table under the key `USER#<login>` and the
sort key `NOTIF#<created_at as a sortable time key>#<id>`. Every read of an inbox is a query on
the person's key, so one person's notifications never show in another's inbox. The sort key puts
an inbox in time order, which the lists read newest first and the stream reads oldest first.

## Operator commands

The service's binary carries three commands beside `serve` and `handle dispatch`. An operator
runs them in a container of the image, such as `docker compose run --rm notifications-api …`.

- `get <id>` prints the stored notification with that id as JSON, every stored attribute
  included, and fails when no notification has it.
- `list --user <login>` prints that person's notifications as a JSON list, newest first.
- `tail [--once]` prints each event that lands on the `zeta-notifications-tap` queue. With
  `--once` it prints what is queued and exits.
