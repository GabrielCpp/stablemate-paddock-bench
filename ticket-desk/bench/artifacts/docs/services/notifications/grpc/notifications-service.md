---
type: grpc-server
slug: notifications-service
title: Notifications service
---
# Notifications service

The notifications service keeps each person's inbox of [notifications](../concepts/notification.md)
and the phones registered to receive push messages for them. Other services ask it to notify
people with SendNotification. A signed-in person reads the inbox, marks entries read, registers a
phone and watches new entries arrive live over a stream.

Every rpc reads a bearer token from the `authorization` metadata, as the
[callers](../concepts/callers.md) page explains. A service token sends notifications. A person's
token reads and changes only that person's inbox and devices. The two lists page the same way,
as [paging](../concepts/paging.md) explains. A [device](../concepts/device.md) is what turns on
the push channel for a person.

The server answers plaintext gRPC on port 50053, or on the address `GRPC_ADDR` names. It serves
the standard health service and server reflection beside `notifications.v1.NotificationsService`,
and neither of those asks for a token. The [local runbook](../ops/notifications-local.md) brings
it up with everything it calls.

- code: `repo://zeta/notifications/app/container.go::NewContainer` @c3cf3b8ee220
- code: `repo://zeta/notifications/server/server.go::Register` @71cc8b4343a4
- contract: `repo://zeta/proto/notifications/`
- detail: [Notification](../concepts/notification.md)
- serves: notifications.v1.NotificationsService
- entry-url: grpc://localhost:50053

## RPCs

- [send-notification](send-notification.md)
- [list-notifications](list-notifications.md)
- [list-unread](list-unread.md)
- [mark-read](mark-read.md)
- [mark-all-read](mark-all-read.md)
- [register-device](register-device.md)
- [unregister-device](unregister-device.md)
- [stream-notifications](stream-notifications.md)
