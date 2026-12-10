---
type: rpc
slug: send-notification
title: send-notification
---
# send-notification

A service asks for one notice to reach a list of people. The server checks the caller and the
request, then publishes a `notification.requested` event on the `ticket-desk` event bus and
answers with the event's id. It writes nothing itself. The dispatcher picks the event up from
the `zeta-notifications` queue and writes one [notification](../concepts/notification.md) per
distinct recipient, as [dispatch](../concepts/dispatch.md) explains. The notifications show up in
each recipient's [list](list-notifications.md) and [stream](stream-notifications.md) a moment
later.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/SendNotification
- streaming: unary
- request:
  - field: `recipient_ids` (repeated string, required, at least one) the people to notify, by login
  - field: `kind` (string, required) the notice's kind, such as `ticket.comment`
  - field: `title` (string, required) the one-line notice
  - field: `body` (string, optional) the longer text
  - field: `ticket_id` (string, optional) the ticket the notice is about
  - field: `asset_id` (string, optional) the asset the notice is about
  - field: `actor_id` (string) read by nothing. The actor is the calling service
  - notes: metadata `authorization: Bearer <service token>` is required. Metadata `x-service-name` names the calling service, and the event's actor becomes `svc:<name>`, else `svc`
- response:
  - field: `event_id` (string) the id of the published `notification.requested` event
- fixture: recipient-lists — the seeded `alex` login, as a recipient list
- status: OK with the id of the published event when a service sends a complete request
- verify: grpc_status(code="OK")
- verify: json_path(path="eventId", matches="^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="recipient_ids", value="@recipient-lists.alex")
- arrange: body(field="kind", value="qa.send")
- arrange: body(field="title", value="Send answers an event id")
- status: INVALID_ARGUMENT when `recipient_ids` is empty
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="kind", value="qa.send")
- arrange: body(field="title", value="Nobody to notify")
- status: INVALID_ARGUMENT when `kind` is empty
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="recipient_ids", value="@recipient-lists.alex")
- arrange: body(field="title", value="No kind")
- status: INVALID_ARGUMENT when `title` is empty
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="recipient_ids", value="@recipient-lists.alex")
- arrange: body(field="kind", value="qa.send")
- arrange: body(field="body", value="A body is no title")
- auth: PERMISSION_DENIED when a signed-in person calls it, because only services send notifications
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="recipient_ids", value="@recipient-lists.alex")
- arrange: body(field="kind", value="qa.send")
- arrange: body(field="title", value="A customer cannot send")
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: body(field="recipient_ids", value="@recipient-lists.alex")
- arrange: body(field="kind", value="qa.send")
- arrange: body(field="title", value="Anonymous")
- auth: UNAUTHENTICATED when the bearer token is not one the identity provider signed
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: header(name="authorization", value="Bearer not-a-real-token")
- arrange: body(field="recipient_ids", value="@recipient-lists.alex")
- arrange: body(field="kind", value="qa.send")
- arrange: body(field="title", value="Forged")
- code: `repo://zeta/notifications/server/server.go::SendNotification` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::Send` @e5e2d700183f
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Callers](../concepts/callers.md)
