---
type: endpoint
slug: mark-all-read
title: mark-all-read
---
# mark-all-read

The "Mark all as read" button of the inbox. Every unread message of the caller's inbox becomes read,
and the answer counts them. The route reads no body. [Mark everything read](../flows/mark-everything-read.md)
shows the count when unread messages wait.

The cases sign in as Alex Agent.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/notifications:readAll
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"marked": 2}`
- status: 200 counting the messages it marked read
- arrange: no_body()
- verify: http_status(code=200, path="/v1/notifications:readAll")
- verify: json_path(path="$.marked", matches="^[0-9]+$")
- auth: a signed-in person, not a service
- arrange: no_body()
- verify: http_status(code=401, path="/v1/notifications:readAll")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.MarkAllRead` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.MarkAllRead` @04e3f5cec4c4
- moves: to [Notification read](mobile-gateway.md#notification-read)

## Invocations

### nothing-left-unread

- on: [mark-all-read](mark-all-read.md)
- trigger: Alex taps "Mark all as read" a second time
- does: answers 200 and counts nothing, as the inbox holds no unread message any more
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: no_body()
- verify: http_status(code=200, path="/v1/notifications:readAll")
- verify: json_path(path="$.marked", equals=0)
- moves: none, because every message was read already
