---
type: rpc
slug: cancel-ticket
title: CancelTicket
---
# CancelTicket

Staff cancel any ticket that is not already closed or cancelled. A non-blank reason is stored as an internal comment that reads `Cancelled: <reason>`. See [ticket lifecycle](../concepts/ticket-lifecycle.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/CancelTicket
- streaming: unary
- request:
  - field: `ticket_id`, `reason` (optional)
- response:
  - field: the updated Ticket
- status: OK cancelled when an agent cancels an open ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="reason", value="Duplicate of another ticket")
- verify: json_path(path="$.status", equals="TICKET_STATUS_CANCELLED")
- status: FAILED_PRECONDITION when the ticket is already cancelled
- fixture: [cancelled-ticket](../fixtures/cancelled-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@cancelled-ticket.id")
- verify: grpc_status(code="FAILED_PRECONDITION")
- status: PERMISSION_DENIED when a customer cancels their own ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [ticket lifecycle](../concepts/ticket-lifecycle.md)
