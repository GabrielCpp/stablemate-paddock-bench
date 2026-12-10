---
type: endpoint
slug: mark-read
title: mark-read
---
# mark-read

Opening an inbox message marks it read. The phone sends the ids of the messages the caller opened,
and the answer counts how many of them were unread and are now read.

The notifications service looks only at the caller's own inbox. An id of a message that is already
read, of someone else's message or of no message at all is skipped and not counted.

The cases sign in as Alex Agent.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/notifications:read
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- fixture: [Read notification](../fixtures/read-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"marked": 1}`
- status: 200 counting the unread message the caller opened
- arrange: body(field="ids", value="@unread-notification.ids")
- verify: http_status(code=200, path="/v1/notifications:read")
- verify: json_path(path="$.marked", equals=1)
- auth: a signed-in person, not a service
- arrange: body(field="ids", value="@unread-notification.ids")
- verify: http_status(code=401, path="/v1/notifications:read")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.MarkRead` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.MarkRead` @04e3f5cec4c4
- moves: to [Notification read](mobile-gateway.md#notification-read)

## Invocations

### already-read

- on: [mark-read](mark-read.md)
- trigger: Alex opens a message Alex read before
- does: answers 200 and counts nothing for the message that is already read
- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Read notification](../fixtures/read-notification.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="ids", value="@read-notification.ids")
- verify: http_status(code=200, path="/v1/notifications:read")
- verify: json_path(path="$.marked", equals=0)
- moves: none, because the message was read already
