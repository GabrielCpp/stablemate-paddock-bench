---
type: rpc
slug: remove-watcher
title: RemoveWatcher
---
# RemoveWatcher

A person who may read a ticket stops watching it. Without a `user_id` the caller stops. Staff remove anyone. A customer removes only themselves. See [who may do what](../concepts/access.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/RemoveWatcher
- streaming: unary
- request:
  - field: `ticket_id`, `user_id` (optional, the caller when empty)
- response:
  - field: the updated Ticket with `watcherIds`
- status: OK without the caller when a customer stops watching
- fixture: [watched-ticket](../fixtures/watched-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@watched-ticket.id")
- verify: json_path(path="$.watcherIds", absent=True)
- status: PERMISSION_DENIED when a customer removes someone else
- fixture: [watched-ticket](../fixtures/watched-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@watched-ticket.id")
- arrange: body(field="user_id", value="dana")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/ticket.go@18d3759d26bd
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [who may do what](../concepts/access.md)
