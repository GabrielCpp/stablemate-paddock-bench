---
type: rpc
slug: assign-ticket
title: AssignTicket
---
# AssignTicket

Staff give a ticket to an agent, to a team, or both. An assignee must be an agent or an admin, and the ticket takes that person's team unless the request names another team. An open ticket becomes triaged. A closed or cancelled ticket takes no assignment. See [ticket lifecycle](../concepts/ticket-lifecycle.md).

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/AssignTicket
- streaming: unary
- request:
  - field: `ticket_id`, `assignee_id` (an agent's sub), `team_id`; at least one of the last two
- response:
  - field: the updated Ticket
- status: OK triaged on the named team with nobody assigned when only a team is given for an open ticket
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="team_id", value="network")
- verify: json_path(path="$.status", equals="TICKET_STATUS_TRIAGED")
- verify: json_path(path="$.teamId", equals="network")
- verify: json_path(path="$.assigneeId", absent=True)
- status: OK assigned and moved to the agent's own team when the same ticket is then given to an agent
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="assignee_id", value="alex")
- verify: json_path(path="$.assigneeId", equals="alex")
- verify: json_path(path="$.teamId", equals="workplace")
- status: INVALID_ARGUMENT when the assignee is a customer
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="assignee_id", value="dana")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: FAILED_PRECONDITION when the ticket is cancelled
- fixture: [cancelled-ticket](../fixtures/cancelled-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@cancelled-ticket.id")
- arrange: body(field="assignee_id", value="alex")
- verify: grpc_status(code="FAILED_PRECONDITION")
- status: PERMISSION_DENIED when a customer assigns
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="assignee_id", value="alex")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/domain/ticket.go@18d3759d26bd
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- detail: [ticket lifecycle](../concepts/ticket-lifecycle.md)
