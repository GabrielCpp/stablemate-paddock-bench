---
type: concept
slug: device
title: Device
---
# Device

A device is a phone a person registered for push messages, with
[RegisterDevice](../grpc/register-device.md). It holds the push token the push provider
addresses the phone by, the platform, `android` or `ios`, the app's version and the time the
server registered it. It lives in the `devices` DynamoDB table under the key `USER#<login>` and
the sort key `DEVICE#<push token>`. So one person holds one device per token, and registering a
token again replaces it. [UnregisterDevice](../grpc/unregister-device.md) deletes it.

No rpc lists a person's devices. A device shows only in what the [dispatcher](dispatch.md) does:
while a person has at least one, their notifications of a kind they want pushed carry the `push`
channel, and the push provider gets one message per device.

The stack's seed registers one android device for the customer `casey`, push token
`device-token-casey-1`, app version `1.0.0`.
