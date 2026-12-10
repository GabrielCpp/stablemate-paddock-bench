---
type: rpc
slug: search-tickets
title: SearchTickets
---
# SearchTickets

Staff search every ticket by free text. The query is trimmed and matched without regard to case against the start of the id, anywhere in the title, anywhere in the description and anywhere in a tag. Matches on the id come first, then matches on the title, then the rest, and within each rank the latest update comes first. Pages work as in [pages](../concepts/pagination.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/SearchTickets
- streaming: unary
- request:
  - field: `query` (string, required), `page_size`, `page_token`
- response:
  - field: `tickets`, `nextPageToken`, `total`
- status: OK with the matching ticket first when the query matches a title in another case
- fixture: none, because the claim reads the seeded ticket TD-3, titled "VPN drops every hour"
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="query", value="vpn DROPS")
- verify: json_path(path="$.tickets[0].id", equals="TD-3")
- status: OK when the query matches only a description
- fixture: none, because the claim reads the seeded ticket TD-2, described "Needed for quarter close."
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="query", value="quarter close")
- verify: json_path(path="$.tickets[0].id", equals="TD-2")
- status: INVALID_ARGUMENT when the query is empty
- fixture: none, because the request is refused before anything is read
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="query", value="")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: PERMISSION_DENIED when a customer searches
- fixture: none, because the request is refused before anything is read
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="query", value="vpn")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/queries.go@7f6c3c2916d9
- code: repo://zeta/ticket/domain/query.go@b3cf69cfc3c9
- code: repo://zeta/ticket/domain/ticket.go@18d3759d26bd
- contract: repo://zeta/proto/ticket/v1/ticket.proto
