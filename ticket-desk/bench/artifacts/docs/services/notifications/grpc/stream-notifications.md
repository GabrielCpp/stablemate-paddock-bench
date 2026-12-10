---
type: rpc
slug: stream-notifications
title: stream-notifications
---
# stream-notifications

A signed-in person keeps a stream open and receives each new
[notification](../concepts/notification.md) of theirs as the dispatcher writes it. The server notes
the moment the stream opened. Every second it reads the caller's notifications created since that
moment and sends each one it has not sent on this stream before, oldest first. So a notification
arrives once, nothing from before the stream opened is replayed, and another person's
notifications never arrive. Every 25 seconds it also sends a message with `keepalive` true and no
notification, so a client can tell a quiet stream from a dead one. The stream runs until the
client closes it.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/StreamNotifications
- streaming: server
- does:
  - delivers exactly one message for a notification sent to the caller while the stream is open, and none for the same event's notification to another person
- verify: message_count(path="notification", equals=1)
- verify: json_path(path="[0].notification.recipientId", equals="admin")
- verify: json_path(path="[0].notification.kind", equals="qa.live")
- verify: json_path(path="[0].notification.title", matches="^Live notice [0-9]+-1$")
- verify: json_path(path="[0].notification.id", matches="^[0-9a-f]{32}$")
- fixture: sent-notification — a `qa.live` notice to `admin` and `casey`, sent once the stream is open
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: no_body()
- request:
  - notes: the message has no fields. Metadata `authorization: Bearer <person's token>` is required
- response:
  - field: `notification` (Notification) a new notification of the caller's, absent on a keepalive
  - field: `keepalive` (bool) true on the message sent every 25 seconds, absent otherwise
- auth: PERMISSION_DENIED when a service token opens it, because a stream belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: no_body()
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: no_body()
- code: `repo://zeta/notifications/server/server.go::StreamNotifications` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::Subscribe` @e5e2d700183f
- code: `repo://zeta/notifications/service/service.go::Since` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::NotificationsSince` @116e6444d507
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Dispatch](../concepts/dispatch.md)
