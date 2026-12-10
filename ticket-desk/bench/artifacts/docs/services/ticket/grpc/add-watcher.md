---
type: rpc
slug: add-watcher
title: AddWatcher
---
# AddWatcher

A person who may read a ticket starts watching it. Without a `user_id` the caller watches. Staff add anyone the user service knows. A customer adds only themselves. A watcher already on the list is not added twice. A watcher may read the ticket even when they are not its customer. See [who may do what](../concepts/access.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/AddWatcher
- streaming: unary
- request:
  - field: `ticket_id`, `user_id` (optional, the caller when empty)
- response:
  - field: the updated Ticket with `watcherIds`
- status: OK with the caller watching when a customer watches their own ticket without naming anyone
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- verify: json_path(path="$.watcherIds[0]", equals="casey")
- status: OK with the named person added after the existing watcher when an agent then adds another customer
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="user_id", value="dana")
- verify: json_path(path="$.watcherIds[1]", equals="dana")
- verify: count(subject="$.watcherIds", equals=2)
- status: OK with one entry when the caller is already watching
- fixture: [watched-ticket](../fixtures/watched-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@watched-ticket.id")
- verify: count(subject="$.watcherIds", equals=1)
- status: PERMISSION_DENIED when a customer adds someone else
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="user_id", value="dana")
- verify: grpc_status(code="PERMISSION_DENIED")
- status: NOT_FOUND when the person is unknown to the user service
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="user_id", value="nobody-qa")
- verify: grpc_status(code="NOT_FOUND")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/ticket.go@18d3759d26bd
- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [who may do what](../concepts/access.md)
