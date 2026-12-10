---
type: rpc
slug: mark-all-read
title: mark-all-read
---
# mark-all-read

A signed-in person marks every notification in their inbox read at once. The server reads every
[notification](../concepts/notification.md) stored under the caller's login, sets `read` on each
unread one and answers how many it changed. Another person's inbox stays as it was. A second call
right after finds nothing left to mark.

The reply leaves out `marked` when it is 0. The call marks every unread notification the caller
has, whoever caused it, so the claims below run as the seeded agent `blair`.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/MarkAllRead
- streaming: unary
- fixture: blair-inbox — two unread notifications in `blair`'s inbox
- does:
  - marks every unread notification read and counts them, at least the two the fixture sent
- verify: json_path(path="marked", matches="^([2-9]|[1-9][0-9]+)$")
- arrange: header(name="authorization", value="Bearer $BLAIR_TOKEN")
- arrange: no_body()
- does:
  - counts nothing when no unread notification is left
- verify: grpc_status(code="OK")
- verify: json_path(path="marked", absent=true)
- arrange: header(name="authorization", value="Bearer $BLAIR_TOKEN")
- arrange: no_body()
- request:
  - notes: the message has no fields. Metadata `authorization: Bearer <person's token>` is required
- response:
  - field: `marked` (int32) how many notifications went from unread to read
- auth: PERMISSION_DENIED when a service token calls it, because an inbox belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: no_body()
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: no_body()
- code: `repo://zeta/notifications/server/server.go::MarkAllRead` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::MarkAllRead` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::MarkRead` @116e6444d507
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Notification](../concepts/notification.md)
