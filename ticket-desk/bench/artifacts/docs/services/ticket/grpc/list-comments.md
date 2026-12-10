---
type: rpc
slug: list-comments
title: ListComments
---
# ListComments

Anyone who may read a ticket lists its comments, oldest first. Staff see internal comments. Customers see only public ones. The seeded ticket `TD-3` holds one comment, Alex's internal note "Checking the gateway logs.". Pages work as in [pages](../concepts/pagination.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/ListComments
- streaming: unary
- request:
  - field: `ticket_id`, `page_size`, `page_token`
- response:
  - field: `comments` (each a Comment), `nextPageToken`
- status: OK with internal comments when an agent lists them
- fixture: none, because the claim reads the seeded ticket TD-3 and changes nothing
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="TD-3")
- verify: json_path(path="$.comments[0].body", equals="Checking the gateway logs.")
- verify: json_path(path="$.comments[0].internal", equals=True)
- status: OK without the internal comments when the ticket's customer lists them
- fixture: none, because the claim reads the seeded ticket TD-3 and changes nothing
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="TD-3")
- verify: json_path(path="$.comments", absent=True)
- status: PERMISSION_DENIED when another customer lists them
- fixture: none, because the claim reads the seeded ticket TD-3 and changes nothing
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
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
