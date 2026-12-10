---
type: endpoint
slug: list-notifications
title: list-notifications
---
# list-notifications

The inbox: every message the desk sent the caller, newest first, one page at a time, with the
number still unread. With `unread_only=true` the list holds unread messages only. The unread count
always counts every unread message, whatever page the phone asked for.

Each item says what it is about (`kind`, such as `ticket.comment` or `sla.breached`), its title and
text, the ticket or the device it concerns (`""` when none), whether the caller read it, and when
it was sent. Paging follows [Phone JSON](../concepts/phone-json.md#lists).

The cases sign in as Alex Agent, whose inbox holds an unread reply on TD-4 and, newer, a status
change on TD-11 that Alex already read.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/notifications
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- fixture: [Read notification](../fixtures/read-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"items": [{"id": "book-1761472800123456789", "kind": "ticket.comment", "title": "New reply on TD-4", "body": "Dana answered your question.", "ticketId": "TD-4", "assetId": "", "read": false, "createdAt": "2026-10-26T10:00:00.123456789Z"}], "nextPageToken": "", "unreadCount": 1}`
  - field: `items` holds inbox items, each with `id`, `kind`, `title`, `body`, `ticketId`, `assetId`, `read` and `createdAt`
  - field: `unreadCount` counts every unread item of the caller's inbox
- status: 200 with a page of the inbox
- verify: http_status(code=200, path="/v1/notifications")
- verify: json_path(path="$.items[0].id", matches=".")
- errors: 400 when the page token is not one the inbox handed out
- verify: http_status(code=400, path="/v1/notifications?page_token=zzz")
- verify: json_path(path="$.message", equals="invalid page token")
- auth: a signed-in person, not a service
- verify: http_status(code=401, path="/v1/notifications")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.ListNotifications` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.ListNotifications` @04e3f5cec4c4
- code: `repo://zeta/mobile-gateway/service/more.go::inbox` @04e3f5cec4c4

## Invocations

### whole-inbox

- on: [list-notifications](list-notifications.md)
- trigger: Alex opens the inbox
- does: answers 200 with read and unread messages together, newest first
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- fixture: [Read notification](../fixtures/read-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/notifications")
- verify: json_path(path="$.items[0].id", equals="@read-notification.notification_id")
- verify: json_path(path="$.items[0].read", equals=true)
- verify: json_path(path="$.items[1].id", equals="@unread-notification.notification_id")
- verify: json_path(path="$.items[1].read", equals=false)

### unread-only

- on: [list-notifications](list-notifications.md)
- trigger: Alex filters the inbox to unread messages
- does: answers 200 and leaves read messages out
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- fixture: [Read notification](../fixtures/read-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/notifications?unread_only=true")
- verify: json_path(path="$.items[0].id", equals="@unread-notification.notification_id")
- verify: json_path(path="$.items[0].kind", equals="ticket.comment")
- verify: json_path(path="$.items[0].title", equals="New reply on TD-4")
- verify: json_path(path="$.items[0].ticketId", equals="TD-4")
- verify: json_path(path="$.items[0].assetId", equals="")

### unread-count-on-one-page

- on: [list-notifications](list-notifications.md)
- trigger: Alex's phone asks for one message per page
- does: answers 200 with one message, the token of the next page, and the count of every unread message
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- fixture: [Read notification](../fixtures/read-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/notifications?page_size=1")
- verify: count(subject="$.items", equals=1)
- verify: json_path(path="$.items[0].read", equals=true)
- verify: json_path(path="$.unreadCount", matches="^[1-9][0-9]*$")
- verify: json_path(path="$.nextPageToken", equals="bzox")
