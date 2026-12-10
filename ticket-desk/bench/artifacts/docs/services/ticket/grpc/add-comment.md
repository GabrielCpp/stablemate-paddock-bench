---
type: rpc
slug: add-comment
title: AddComment
---
# AddComment

Staff and the ticket's parties (its customer and its assignee) comment on a ticket that is not closed or cancelled. The text is trimmed and must hold 1 to 4000 characters. Only staff write internal comments, which customers never see. Each `@login` in the text that names a known person other than the author is recorded as a mention, once. A customer's reply on a ticket pending the customer moves it back to in progress. See [who may do what](../concepts/access.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/AddComment
- streaming: unary
- request:
  - field: `ticket_id`, `body` (required, trimmed, at most 4000 characters), `internal` (staff only), `attachment_ids`
- response:
  - field: the stored Comment: `id`, `ticketId`, `authorId`, `body`, `internal`, `attachmentIds`, `mentions`, `createdAt`
- status: OK with the text trimmed and the caller as author when the customer comments on their ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="body", value="   Still broken this morning.   ")
- verify: json_path(path="$.body", equals="Still broken this morning.")
- verify: json_path(path="$.authorId", equals="casey")
- status: OK with each known person named by `@login` recorded once as a mention
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="body", value="@casey please confirm, @casey and @nobody-qa")
- verify: json_path(path="$.mentions[0]", equals="casey")
- verify: count(subject="$.mentions", equals=1)
- status: OK internal when an agent writes an internal comment
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="body", value="Checked the warranty.")
- arrange: body(field="internal", value=True)
- verify: json_path(path="$.internal", equals=True)
- status: PERMISSION_DENIED when a customer writes an internal comment
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="body", value="Secret note")
- arrange: body(field="internal", value=True)
- verify: grpc_status(code="PERMISSION_DENIED")
- status: INVALID_ARGUMENT when the text is only spaces
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="body", value="   ")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: FAILED_PRECONDITION when the ticket is cancelled
- fixture: [cancelled-ticket](../fixtures/cancelled-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@cancelled-ticket.id")
- arrange: body(field="body", value="Any news?")
- verify: grpc_status(code="FAILED_PRECONDITION")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/ticket.go@18d3759d26bd
- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [who may do what](../concepts/access.md)
