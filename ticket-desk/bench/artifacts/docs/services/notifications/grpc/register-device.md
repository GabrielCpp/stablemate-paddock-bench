---
type: rpc
slug: register-device
title: register-device
---
# register-device

A signed-in person registers a phone for push messages. The server checks the platform and the
push token, then writes a [device](../concepts/device.md) under the caller's login, keyed by the
push token, with the time it registered it. Registering a token the caller already registered
replaces that device. The reply echoes what it stored. Once a person has a device, the dispatcher
adds push delivery to their notifications of every kind they want pushed, as
[dispatch](../concepts/dispatch.md) explains.

The claims below run as the seeded agent `alex`, with a push token no earlier run used.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/RegisterDevice
- streaming: unary
- request:
  - field: `platform` (string, required) `android` or `ios`, in lower case
  - field: `push_token` (string, required) the token the push provider addresses the phone by
  - field: `app_version` (string, optional) the app's version on the phone
  - notes: metadata `authorization: Bearer <person's token>` is required
- response:
  - field: `push_token` (string) the stored push token
  - field: `platform` (string) the stored platform
  - field: `app_version` (string) the stored app version
  - field: `registered_at` (Timestamp) when the server stored the device, RFC 3339 in UTC
- fixture: fresh-push-token — a push token no earlier run registered
- status: OK with the stored device when a person registers an android phone
- verify: grpc_status(code="OK")
- verify: json_path(path="pushToken", equals="@fresh-push-token.value")
- verify: json_path(path="platform", equals="android")
- verify: json_path(path="appVersion", equals="2.0.0")
- verify: json_path(path="registeredAt", matches="^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]+)?Z$")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="platform", value="android")
- arrange: body(field="push_token", value="@fresh-push-token.value")
- arrange: body(field="app_version", value="2.0.0")
- status: OK with the replaced device when the same token registers again, here as an ios phone on a newer app
- verify: json_path(path="platform", equals="ios")
- verify: json_path(path="appVersion", equals="2.1.0")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="platform", value="ios")
- arrange: body(field="push_token", value="@fresh-push-token.value")
- arrange: body(field="app_version", value="2.1.0")
- status: INVALID_ARGUMENT when the platform is neither `android` nor `ios`
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="platform", value="windows")
- arrange: body(field="push_token", value="@fresh-push-token.value")
- status: INVALID_ARGUMENT when the platform is spelt in capitals, as `Android`
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="platform", value="Android")
- arrange: body(field="push_token", value="@fresh-push-token.value")
- status: INVALID_ARGUMENT when the push token is empty
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="platform", value="ios")
- auth: PERMISSION_DENIED when a service token calls it, because a device belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="platform", value="ios")
- arrange: body(field="push_token", value="@fresh-push-token.value")
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: body(field="platform", value="ios")
- arrange: body(field="push_token", value="@fresh-push-token.value")
- code: `repo://zeta/notifications/server/server.go::RegisterDevice` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::RegisterDevice` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::PutDevice` @116e6444d507
- code: `repo://zeta/notifications/domain/notification.go::ValidPlatform` @54ac64aa9318
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Device](../concepts/device.md)
