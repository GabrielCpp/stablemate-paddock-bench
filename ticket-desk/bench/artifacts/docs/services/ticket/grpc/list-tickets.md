---
type: rpc
slug: list-tickets
title: ListTickets
---
# ListTickets

Staff list the queue with filters, a sort and pages. Every filter given must match: any of the listed statuses, the category, the priority, the assignee, the team, a tag the ticket carries, the customer, and a creation time at or after `created_after` and before `created_before`. Without a sort the newest update comes first. The priority sort ranks low, normal, high, critical. The SLA sort puts tickets with a due time first, earliest first, and terminal tickets count as having none. Pages hold 25 tickets unless `page_size` asks for 1 to 100, and a larger size is cut to 100. See [pages](../concepts/pagination.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/ListTickets
- streaming: unary
- request:
  - field: `statuses`, `category`, `priority`, `assignee_id`, `team_id`, `tag`, `customer_id`, `created_after`, `created_before`, `sort` (TicketSort), `descending`, `page_size`, `page_token`
- response:
  - field: `tickets` (the page), `nextPageToken` (empty on the last page), `total` (every match, across all pages)
- status: PERMISSION_DENIED when a customer lists the queue
- fixture: none, because the request is refused before anything is read
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="team_id", value="network")
- verify: grpc_status(code="PERMISSION_DENIED")
- status: OK with the critical ticket first when the network team's queue is sorted by priority, highest first
- fixture: none, because the claim reads the seeded network tickets TD-3, TD-10 and TD-13 and changes nothing
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="team_id", value="network")
- arrange: body(field="sort", value="TICKET_SORT_PRIORITY")
- arrange: body(field="descending", value=True)
- verify: json_path(path="$.tickets[0].priority", equals="TICKET_PRIORITY_CRITICAL")
- status: OK with a low or normal ticket first when the same queue is sorted by priority, lowest first
- fixture: none, because the claim reads the seeded network tickets, among them the normal TD-13, and changes nothing
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="team_id", value="network")
- arrange: body(field="sort", value="TICKET_SORT_PRIORITY")
- verify: json_path(path="$.tickets[0].priority", matches="^TICKET_PRIORITY_(LOW|NORMAL)$")
- status: OK with only the tickets that carry the tag when a tag filter is given
- fixture: none, because the claim reads the seeded ticket TD-3, the one ticket tagged vpn
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="tag", value="vpn")
- verify: count(subject="$.tickets", equals=1)
- verify: json_path(path="$.total", equals=1)
- status: OK with a next page token of exactly `bzox` when a page of one ticket is asked for
- fixture: none, because the claim reads the seeded queue and changes nothing
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="page_size", value=1)
- verify: json_path(path="$.nextPageToken", equals="bzox")
- verify: count(subject="$.tickets", equals=1)
- status: INVALID_ARGUMENT when the page token is not one the service handed out
- fixture: none, because the request is refused before a page is cut
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="page_token", value="not-a-token")
- verify: grpc_status(code="INVALID_ARGUMENT")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/server/convert.go@602218468317
- code: repo://zeta/ticket/service/queries.go@7f6c3c2916d9
- code: repo://zeta/ticket/domain/query.go@b3cf69cfc3c9
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [pages](../concepts/pagination.md)
