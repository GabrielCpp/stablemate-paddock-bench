---
type: rpc
slug: transition-ticket
title: TransitionTicket
---
# TransitionTicket

Staff move a ticket forward along its lifecycle. The allowed moves are open to triaged or in progress, triaged to in progress or pending customer, in progress to pending customer or resolved, pending customer to in progress or resolved, and resolved to closed. Any other move is refused. A non-blank comment is stored as a public comment by the caller. A resolved ticket records when it was resolved, and the `autoclose` handler of the ticket binary later closes a resolved ticket nobody answered for 72 hours, the same move as resolved to closed here. See [ticket lifecycle](../concepts/ticket-lifecycle.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/TransitionTicket
- streaming: unary
- request:
  - field: `ticket_id`, `to_status` (required, not unspecified), `comment` (optional public comment)
- response:
  - field: the updated Ticket
- status: FAILED_PRECONDITION when an open ticket is moved straight to resolved
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="to_status", value="TICKET_STATUS_RESOLVED")
- verify: grpc_status(code="FAILED_PRECONDITION")
- status: OK in progress when an agent then starts work on the same open ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="to_status", value="TICKET_STATUS_IN_PROGRESS")
- verify: json_path(path="$.status", equals="TICKET_STATUS_IN_PROGRESS")
- status: OK pending customer when an agent asks the customer a question on an in-progress ticket
- fixture: [in-progress-ticket](../fixtures/in-progress-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@in-progress-ticket.id")
- arrange: body(field="to_status", value="TICKET_STATUS_PENDING_CUSTOMER")
- arrange: body(field="comment", value="Which model is it?")
- verify: json_path(path="$.status", equals="TICKET_STATUS_PENDING_CUSTOMER")
- status: OK closed when an agent closes a resolved ticket
- fixture: [resolved-ticket](../fixtures/resolved-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@resolved-ticket.id")
- arrange: body(field="to_status", value="TICKET_STATUS_CLOSED")
- verify: json_path(path="$.status", equals="TICKET_STATUS_CLOSED")
- status: INVALID_ARGUMENT when the target status is unspecified
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: PERMISSION_DENIED when a customer moves their own ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="to_status", value="TICKET_STATUS_TRIAGED")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- code: repo://zeta/ticket/handlers/autoclose.go@800d05083dbb
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [ticket lifecycle](../concepts/ticket-lifecycle.md)
