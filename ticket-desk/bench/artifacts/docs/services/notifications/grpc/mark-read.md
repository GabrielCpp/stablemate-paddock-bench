---
type: rpc
slug: mark-read
title: mark-read
---
# mark-read

A signed-in person marks some of their notifications read, by id. The server reads every
[notification](../concepts/notification.md) stored under the caller's login and sets `read` on
each one that is still unread and whose id the request names. It answers how many it changed.
An id that names someone else's notification, an unknown id, a repeated id or an id already read
changes nothing and counts nothing. The read flag shows in
[ListNotifications](list-notifications.md), and the notification leaves
[ListUnread](list-unread.md).

The reply leaves out `marked` when it is 0.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/MarkRead
- streaming: unary
- fixture: mark-read-inbox — three unread notifications in `admin`'s inbox
- does:
  - leaves another person's notification alone, so `casey` naming `admin`'s notification marks nothing
- verify: grpc_status(code="OK")
- verify: json_path(path="marked", absent=true)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ids", value="@mark-read-inbox.first_only")
- does:
  - marks a named unread notification once, however many times the request names it
- verify: json_path(path="marked", equals=1)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="ids", value="@mark-read-inbox.first_twice")
- does:
  - counts only the unread ones among the ids it names, so the read oldest and the unread middle one mark 1
- verify: json_path(path="marked", equals=1)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="ids", value="@mark-read-inbox.first_and_second")
- does:
  - ignores an id no inbox holds, so an unknown id beside the unread newest one marks 1
- verify: json_path(path="marked", equals=1)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="ids", value="@mark-read-inbox.unknown_and_last")
- request:
  - field: `ids` (repeated string) the ids of the notifications to mark read
  - notes: metadata `authorization: Bearer <person's token>` is required
- response:
  - field: `marked` (int32) how many notifications went from unread to read
- auth: PERMISSION_DENIED when a service token calls it, because an inbox belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: no_body()
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: no_body()
- code: `repo://zeta/notifications/server/server.go::MarkRead` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::MarkRead` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::MarkRead` @116e6444d507
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Notification](../concepts/notification.md)
