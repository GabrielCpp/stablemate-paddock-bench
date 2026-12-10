---
type: rpc
slug: reopen-ticket
title: ReopenTicket
---
# ReopenTicket

The customer who opened a ticket reopens it after it was resolved, within the reopen window, seven days by default (`TICKET_REOPEN_WINDOW`). The ticket goes back to open and forgets when it was resolved. Nobody else reopens a ticket, and a ticket that is not resolved cannot be reopened. See [ticket lifecycle](../concepts/ticket-lifecycle.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/ReopenTicket
- streaming: unary
- request:
  - field: `ticket_id`
- response:
  - field: the updated Ticket
- status: OK open when the customer reopens a ticket resolved moments ago
- fixture: [resolved-ticket](../fixtures/resolved-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@resolved-ticket.id")
- verify: json_path(path="$.status", equals="TICKET_STATUS_OPEN")
- status: FAILED_PRECONDITION when the customer reopens a ticket that is still open
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- verify: grpc_status(code="FAILED_PRECONDITION")
- status: PERMISSION_DENIED when an agent reopens a customer's resolved ticket
- fixture: [resolved-ticket](../fixtures/resolved-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@resolved-ticket.id")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [ticket lifecycle](../concepts/ticket-lifecycle.md)
