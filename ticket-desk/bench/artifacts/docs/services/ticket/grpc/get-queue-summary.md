---
type: rpc
slug: get-queue-summary
title: GetQueueSummary
---
# GetQueueSummary

Staff read counts over every ticket: the total, and one count per status, category, priority and team, each keyed by the lower-case name (`open`, `hardware`, `normal`, `network`). A ticket with no team counts under `unassigned`. `oldestOpenAgeSeconds` is the age in whole seconds of the oldest ticket still open, and 0 when none is open.

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/GetQueueSummary
- streaming: unary
- request:
  - field: none
- response:
  - field: `total`, `byStatus`, `byCategory`, `byPriority`, `byTeam` (maps of name to count), `oldestOpenAgeSeconds` (int64, written as a JSON string)
- status: OK with teamless tickets counted under `unassigned` and the network team under its id
- fixture: none, because the claim reads the seeded queue, where TD-1, TD-2 and TD-14 have no team and TD-3 sits with team network
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: no_body()
- verify: json_path(path="$.byTeam.unassigned", matches="^[1-9][0-9]*$")
- verify: json_path(path="$.byTeam.network", matches="^[1-9][0-9]*$")
- verify: json_path(path="$.byStatus.open", matches="^[1-9][0-9]*$")
- status: OK with the oldest open ticket's age in seconds, over a day for the seeded TD-1
- fixture: none, because the seeded TD-1 was created 30 hours before the seed ran and is still open
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: no_body()
- verify: json_path(path="$.oldestOpenAgeSeconds", matches="^[0-9]{6,}$")
- status: PERMISSION_DENIED when a customer reads the summary
- fixture: none, because the request is refused before anything is read
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: no_body()
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/queries.go@7f6c3c2916d9
- code: repo://zeta/ticket/domain/query.go@b3cf69cfc3c9
- contract: repo://zeta/proto/ticket/v1/ticket.proto
