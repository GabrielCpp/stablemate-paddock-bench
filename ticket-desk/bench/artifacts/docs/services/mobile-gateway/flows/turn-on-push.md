---
type: flow
slug: turn-on-push
title: Turn on push
---
# Turn on push

Casey allows push messages on an Android phone. The phone registers its push token with the
gateway.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- start: Casey is signed in on an Android phone
- steps:
  - [register-device](../http/register-device.md)
- end: the gateway took the registration and answered the empty object
- verify: json_path(path="$", matches="^\\{\\}$")
