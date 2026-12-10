---
type: endpoint
slug: register-device
title: register-device
---
# register-device

The phone asks to receive push messages. It sends its platform, the push token the platform gave it
and the app's version. The notifications service keeps the registration under the caller and the
token, so the same token sent again replaces the earlier registration. The desk then sends a push
to that token whenever it tells the caller about a change. The answer is the empty object, the
exact text `{}`.

The platform is `android` or `ios`, in lowercase. The push token must not be empty.

The cases sign in as Casey, each with a push token of its own.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/devices
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{}`
- status: 200 with the empty object
- arrange: body(field="platform", value="android")
- arrange: body(field="push_token", value="book-push-token-android")
- arrange: body(field="app_version", value="3.4.0")
- verify: http_status(code=200, path="/v1/devices")
- verify: json_path(path="$", matches="^\\{\\}$")
- errors: 400 when the platform is not spelled `android` or `ios` exactly, as `Android` is not
- arrange: body(field="platform", value="Android")
- arrange: body(field="push_token", value="book-push-token-capital")
- verify: http_status(code=400, path="/v1/devices")
- verify: json_path(path="$.message", equals="platform must be android or ios")
- errors: 400 when the push token is empty
- arrange: body(field="platform", value="android")
- arrange: body(field="push_token", value="")
- verify: http_status(code=400, method="POST", path="/v1/devices")
- verify: json_path(path="$.message", equals="push_token is required")
- auth: a signed-in person, not a service
- arrange: body(field="platform", value="android")
- arrange: body(field="push_token", value="book-push-token-anonymous")
- verify: http_status(code=401, path="/v1/devices")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.RegisterDevice` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.RegisterDevice` @04e3f5cec4c4
- moves: none, because no route of the gateway reads a push registration back

## Invocations

### iphone

- on: [register-device](register-device.md)
- trigger: Casey allows push messages on an iPhone
- does: answers 200 and registers the iPhone as it registers an Android phone
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="platform", value="ios")
- arrange: body(field="push_token", value="book-push-token-ios")
- arrange: body(field="app_version", value="3.4.0")
- verify: http_status(code=200, path="/v1/devices")
- verify: json_path(path="$.message", absent=true)
- moves: none, because no route of the gateway reads a push registration back
