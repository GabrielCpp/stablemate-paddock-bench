---
type: rpc
slug: update-ticket
title: UpdateTicket
---
# UpdateTicket

Staff edit a ticket's title, description, category, priority or tags. With an `update_mask` only the listed fields change, a mask that lists no field is refused, and a mask that lists any other field is refused. Without a mask every field the request fills changes and an empty one is left alone. A title is trimmed and must hold 1 to 200 characters. Tags are replaced as a whole. Every changed field is written to the ticket's [history](list-history.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/UpdateTicket
- streaming: unary
- request:
  - field: `ticket_id`, `title`, `description`, `category`, `priority`, `tags`, `update_mask` (a FieldMask whose paths are among `title`, `description`, `category`, `priority`, `tags`)
- response:
  - field: the updated Ticket
- status: OK with only the filled fields changed when no mask is sent
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="priority", value="TICKET_PRIORITY_HIGH")
- verify: json_path(path="$.priority", equals="TICKET_PRIORITY_HIGH")
- verify: json_path(path="$.title", equals="QA fixture ticket")
- status: OK with the new title and the old description when the mask lists only the title
- fixture: [open-ticket](../fixtures/open-ticket.md)
- fixture: [update-masks](../fixtures/update-masks.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="title", value="QA retitled")
- arrange: body(field="description", value="This description is not in the mask.")
- arrange: body(field="update_mask", value="@update-masks.title")
- verify: json_path(path="$.title", equals="QA retitled")
- verify: json_path(path="$.description", equals="Opened by the open-ticket fixture.")
- status: INVALID_ARGUMENT when the mask names a field that cannot be edited
- fixture: [open-ticket](../fixtures/open-ticket.md)
- fixture: [update-masks](../fixtures/update-masks.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="update_mask", value="@update-masks.status")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: PERMISSION_DENIED when a customer edits their own ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="title", value="QA customer retitle")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- contract: repo://zeta/proto/ticket/v1/ticket.proto
