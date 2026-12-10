---
type: rpc
slug: list-my-tickets
title: ListMyTickets
---
# ListMyTickets

Any signed-in person lists the tickets they opened, whatever their role. Tickets still in play come before closed and cancelled ones, and within each group the latest update comes first. Pages work as in [pages](../concepts/pagination.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/ListMyTickets
- streaming: unary
- request:
  - field: `page_size`, `page_token`
- response:
  - field: `tickets`, `nextPageToken`, `total` (every ticket the caller opened)
- status: OK with only the caller's own tickets
- fixture: none, because the claim reads Dana's seeded tickets and changes nothing
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: body(field="page_size", value=100)
- verify: count(subject="$.tickets[?(@.customerId!='dana')]", equals=0)
- verify: json_path(path="$.tickets[0].customerId", equals="dana")
- status: OK with a ticket still in play first, ahead of Dana's closed and cancelled tickets
- fixture: none, because the claim reads Dana's seeded tickets, two of them closed and cancelled
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: body(field="page_size", value=1)
- verify: json_path(path="$.tickets[0].status", matches="^TICKET_STATUS_(OPEN|TRIAGED|IN_PROGRESS|PENDING_CUSTOMER|RESOLVED)$")
- verify: json_path(path="$.nextPageToken", equals="bzox")
- status: INVALID_ARGUMENT when the page token is not one the service handed out
- fixture: none, because the request is refused before a page is cut
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="page_token", value="not-a-token")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: UNAUTHENTICATED when the call carries no bearer token
- fixture: none, because the request is refused before anything is read
- arrange: body(field="page_size", value=1)
- verify: grpc_status(code="UNAUTHENTICATED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/queries.go@7f6c3c2916d9
- code: repo://zeta/ticket/domain/query.go@b3cf69cfc3c9
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [pages](../concepts/pagination.md)
