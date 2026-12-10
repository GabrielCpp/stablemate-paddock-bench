---
type: rpc
slug: list-history
title: ListHistory
---
# ListHistory

Staff read a ticket's history: one entry per field a change touched, with the old and the new value as text, who made the change and when, oldest first. SLA state and the resolution time are not recorded. The seeded ticket `TD-3` holds two entries written by the seed, status from `open` to `triaged` and `assignee_id` from empty to `blair`. Pages work as in [pages](../concepts/pagination.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/ListHistory
- streaming: unary
- request:
  - field: `ticket_id`, `page_size`, `page_token`
- response:
  - field: `entries` (each with `id`, `ticketId`, `field`, `from`, `to`, `actorId`, `at`), `nextPageToken`
- status: OK with the seeded status change first on a seeded ticket
- fixture: none, because the claim reads the seeded ticket TD-3 and changes nothing
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="TD-3")
- verify: json_path(path="$.entries[0].field", equals="status")
- verify: json_path(path="$.entries[0].from", equals="open")
- verify: json_path(path="$.entries[0].to", equals="triaged")
- status: OK with one status entry naming the agent after an agent started work on a new ticket
- fixture: [in-progress-ticket](../fixtures/in-progress-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@in-progress-ticket.id")
- verify: count(subject="$.entries[?(@.field=='status')]", equals=1)
- verify: count(subject="$.entries[?(@.to=='in_progress')]", equals=1)
- status: PERMISSION_DENIED when a customer reads the history of their own ticket
- fixture: none, because the claim reads the seeded ticket TD-3 and changes nothing
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="TD-3")
- verify: grpc_status(code="PERMISSION_DENIED")
- status: NOT_FOUND when no ticket has the id
- fixture: none, because no ticket TD-999999 exists
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="TD-999999")
- verify: grpc_status(code="NOT_FOUND")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/store/store.go@d97d61c760c4
- code: repo://zeta/ticket/app/seed.go@5ccc6326214c
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [pages](../concepts/pagination.md)
