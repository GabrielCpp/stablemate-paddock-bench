---
type: rpc
slug: unregister-device
title: unregister-device
---
# unregister-device

A signed-in person stops push messages to a phone. The server deletes the
[device](../concepts/device.md) the caller registered under that push token. A token the caller
never registered, or already removed, is no error, so the call is safe to repeat. Once the
person has no device left, the dispatcher stops adding push delivery to their notifications, as
[ListNotifications](list-notifications.md) shows.

The claims below run as the seeded agent `morgan` on a phone the fixture registers for the
purpose.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/UnregisterDevice
- streaming: unary
- request:
  - field: `push_token` (string) the token of the device to remove
  - notes: metadata `authorization: Bearer <person's token>` is required
- response:
  - notes: the message has no fields
- fixture: morgan-device — an ios phone registered for `morgan` under a fresh push token
- status: OK with an empty reply when the person removes a phone they registered
- verify: count(subject="$", equals=0)
- arrange: header(name="authorization", value="Bearer $MORGAN_TOKEN")
- arrange: body(field="push_token", value="@morgan-device.push_token")
- status: OK rather than NOT_FOUND when the token names no phone the person has, such as the one just removed
- verify: grpc_status(code="OK")
- arrange: header(name="authorization", value="Bearer $MORGAN_TOKEN")
- arrange: body(field="push_token", value="@morgan-device.push_token")
- auth: PERMISSION_DENIED when a service token calls it, because a device belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="push_token", value="never-registered-token")
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: body(field="push_token", value="never-registered-token")
- code: `repo://zeta/notifications/server/server.go::UnregisterDevice` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::UnregisterDevice` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::DeleteDevice` @116e6444d507
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Device](../concepts/device.md)
