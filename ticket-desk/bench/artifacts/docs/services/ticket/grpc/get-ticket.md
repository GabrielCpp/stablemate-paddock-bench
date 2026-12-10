---
type: rpc
slug: get-ticket
title: GetTicket
---
# GetTicket

A caller reads one ticket with the people around it: the customer, the assignee and the watchers, each as a sub and a display name the user service answers. Staff read every ticket. A customer reads a ticket they opened, are assigned to or watch. The claims read the seeded tickets `zeta seed` loads, through the `seed` command of the ticket binary: `TD-1` is Casey's open laptop ticket and `TD-3` is Casey's triaged VPN ticket assigned to Blair. See [who may do what](../concepts/access.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/GetTicket
- streaming: unary
- request:
  - field: `ticket_id` (string, the `TD-<n>` id)
- response:
  - field: `ticket` (the stored Ticket), `customer` (Party with `sub` and `name`), `assignee` (Party, absent when nobody is assigned), `watchers` (one Party per watcher)
- status: OK when an agent reads a seeded ticket, with the customer and the assignee named
- fixture: none, because the claim reads the seeded ticket TD-3 and changes nothing
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="TD-3")
- verify: json_path(path="$.ticket.title", equals="VPN drops every hour")
- verify: json_path(path="$.customer.name", equals="Casey Customer")
- verify: json_path(path="$.assignee.name", equals="Blair Agent")
- status: OK when a customer reads a ticket they opened
- fixture: none, because the claim reads the seeded ticket TD-1 and changes nothing
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="TD-1")
- verify: json_path(path="$.ticket.id", equals="TD-1")
- verify: json_path(path="$.customer.sub", equals="casey")
- status: PERMISSION_DENIED when a customer reads another customer's ticket
- fixture: none, because the claim reads the seeded ticket TD-1 and changes nothing
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: body(field="ticket_id", value="TD-1")
- verify: grpc_status(code="PERMISSION_DENIED")
- status: NOT_FOUND when no ticket has the id
- fixture: none, because no ticket TD-999999 exists
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="TD-999999")
- verify: grpc_status(code="NOT_FOUND")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- code: repo://zeta/ticket/store/store.go@d97d61c760c4
- code: repo://zeta/ticket/app/seed.go@5ccc6326214c
- code: repo://zeta/ticket/app/commands.go@04f955b46947
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [who may do what](../concepts/access.md)
