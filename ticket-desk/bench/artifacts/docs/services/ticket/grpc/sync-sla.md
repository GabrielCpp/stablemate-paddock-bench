---
type: rpc
slug: sync-sla
title: SyncSla
---
# SyncSla

The SLA service writes a ticket's SLA state: the response and resolution due times, whether each was breached, and whether the clock is paused. Only a caller with the shared service token, whose role is `system`, may call it. The write replaces the whole SLA state, leaves the ticket's `updatedAt` as it was, and adds no history entry.

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/SyncSla
- streaming: unary
- request:
  - field: `ticket_id`, `sla` (`response_due`, `resolution_due`, `response_breached`, `resolution_breached`, `paused`)
  - notes: the service token rides as `authorization: Bearer <SERVICE_TOKEN>`
- response:
  - field: the updated Ticket with `sla`
- status: OK with the SLA state replaced when the service token writes it
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="sla.paused", value=True)
- arrange: body(field="sla.response_breached", value=True)
- verify: json_path(path="$.sla.paused", equals=True)
- verify: json_path(path="$.sla.responseBreached", equals=True)
- status: PERMISSION_DENIED when an agent's token writes it
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="sla.paused", value=True)
- verify: grpc_status(code="PERMISSION_DENIED")
- status: NOT_FOUND when the service token names a ticket that does not exist
- fixture: none, because no ticket TD-999999 exists
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: body(field="ticket_id", value="TD-999999")
- arrange: body(field="sla.paused", value=True)
- verify: grpc_status(code="NOT_FOUND")
- status: UNAUTHENTICATED when the bearer token is not one the service accepts
- fixture: none, because the request is refused before anything is read
- arrange: header(name="authorization", value="Bearer not-a-real-token")
- arrange: body(field="ticket_id", value="TD-1")
- verify: grpc_status(code="UNAUTHENTICATED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- contract: repo://zeta/proto/ticket/v1/ticket.proto
