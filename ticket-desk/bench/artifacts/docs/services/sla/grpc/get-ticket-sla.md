---
type: rpc
slug: get-ticket-sla
title: get-ticket-sla
---
# get-ticket-sla

GetTicketSla answers the two [SLA timers](../concepts/sla-timer.md) of one ticket. Staff read any
ticket's timers. A customer reads them only for a ticket the ticket service lets them read: the
service first asks the ticket service for the ticket with the customer's own token and passes on
its refusal. The timers themselves move only with the ticket's own changes, as
[timer lifecycle](../concepts/timer-lifecycle.md) explains, so each claim below reads a ticket a
fixture moved through the ticket service. The `sla-escalate` process can also raise a breached
ticket's priority, which retargets its timers like any priority change: see
[escalation](../concepts/escalation.md).

The reply is a `TicketSla`:

- `ticketId`: the ticket's id.
- `teamId`: the ticket's team, absent while the ticket has none.
- `paused`: true while the resolution timer is paused, absent otherwise.
- `response` and `resolution`: one `TimerState` each, holding `due`, `remainingMinutes`,
  `targetMinutes`, `running`, `stopped`, `warned`, `breached` and `stoppedAt`.

A field that holds false, zero or nothing is left out of the reply. `due` and `stoppedAt` are
RFC 3339 times in UTC, such as `2026-10-26T09:00:00Z`. `remainingMinutes` is a 64-bit integer, so
the reply spells it as a string, such as `"960"`.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/GetTicketSla
- streaming: unary
- request:
  - body: `GetTicketSlaRequest` with `ticket_id`
  - notes: the `authorization` metadata carries `Bearer <token>` for a customer, an agent or an admin
- response:
  - body: `TicketSla` with `ticketId`, `teamId`, `paused`, `response` and `resolution`
- does: answers both running timers of a ticket a customer just opened, with the targets of the first `normal` policy because `access`/`normal` has none of its own
- fixture: sla-open-ticket category=ACCESS priority=NORMAL
- verify: grpc_status(code="OK")
- verify: json_path(path="ticketId", equals="@sla-open-ticket.id")
- verify: json_path(path="response.targetMinutes", equals=120)
- verify: json_path(path="resolution.targetMinutes", equals=960)
- verify: json_path(path="response.running", equals=True)
- verify: json_path(path="resolution.running", equals=True)
- verify: json_path(path="paused", absent=True)
- arrange: body(field="ticket_id", value="@sla-open-ticket.id")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers a customer the timers of a ticket they opened
- fixture: sla-open-ticket category=ACCESS priority=NORMAL
- verify: grpc_status(code="OK")
- verify: json_path(path="ticketId", equals="@sla-open-ticket.id")
- verify: json_path(path="resolution.targetMinutes", equals=960)
- arrange: body(field="ticket_id", value="@sla-open-ticket.id")
- arrange: header(name="authorization", value="Bearer $CUSTOMER_TOKEN")
- does: answers the response timer already stopped when an agent opened the ticket on a customer's behalf
- fixture: sla-agent-opened-ticket
- verify: grpc_status(code="OK")
- verify: json_path(path="response.stopped", equals=True)
- verify: json_path(path="response.running", absent=True)
- verify: json_path(path="response.targetMinutes", equals=30)
- verify: json_path(path="resolution.targetMinutes", equals=240)
- verify: json_path(path="resolution.running", equals=True)
- arrange: body(field="ticket_id", value="@sla-agent-opened-ticket.id")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers the ticket paused, with its resolution timer neither running nor stopped, while the ticket waits on the customer
- fixture: sla-paused-ticket
- verify: grpc_status(code="OK")
- verify: json_path(path="paused", equals=True)
- verify: json_path(path="teamId", equals="workplace")
- verify: json_path(path="resolution.running", absent=True)
- verify: json_path(path="resolution.stopped", absent=True)
- verify: json_path(path="resolution.remainingMinutes", matches="^(960|959)$")
- verify: json_path(path="response.stopped", equals=True)
- arrange: body(field="ticket_id", value="@sla-paused-ticket.id")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers the resolution timer stopped, with the time it stopped, once the ticket is resolved
- fixture: sla-resolved-ticket
- verify: grpc_status(code="OK")
- verify: json_path(path="resolution.stopped", equals=True)
- verify: json_path(path="resolution.running", absent=True)
- verify: json_path(path="resolution.stoppedAt", matches="^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]+)?Z$")
- verify: json_path(path="paused", absent=True)
- arrange: body(field="ticket_id", value="@sla-resolved-ticket.id")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers the resolution timer running again, and the response timer still stopped, once the customer reopens a resolved ticket
- fixture: sla-reopened-ticket
- verify: grpc_status(code="OK")
- verify: json_path(path="resolution.running", equals=True)
- verify: json_path(path="resolution.stopped", absent=True)
- verify: json_path(path="resolution.stoppedAt", absent=True)
- verify: json_path(path="response.stopped", equals=True)
- arrange: body(field="ticket_id", value="@sla-reopened-ticket.id")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers the new priority's resolution target after an agent raises the priority, and the old response target because the agent's change stopped that timer first
- fixture: sla-reprioritized-ticket
- verify: grpc_status(code="OK")
- verify: json_path(path="resolution.targetMinutes", equals=960)
- verify: json_path(path="response.targetMinutes", equals=480)
- verify: json_path(path="response.stopped", equals=True)
- arrange: body(field="ticket_id", value="@sla-reprioritized-ticket.id")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers the seeded closed ticket `TD-8` with both timers stopped on the `other`/`low` targets its `hardware`/`low` pair falls back to
- fixture: none, because the seed creates `TD-8` and its timers
- verify: grpc_status(code="OK")
- verify: json_path(path="ticketId", equals="TD-8")
- verify: json_path(path="teamId", equals="workplace")
- verify: json_path(path="response.stopped", equals=True)
- verify: json_path(path="resolution.stopped", equals=True)
- verify: json_path(path="response.targetMinutes", equals=480)
- verify: json_path(path="resolution.targetMinutes", equals=2400)
- arrange: body(field="ticket_id", value="TD-8")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- status: NOT_FOUND when no timers exist for the ticket id and the caller is staff
- verify: grpc_status(code="NOT_FOUND")
- arrange: body(field="ticket_id", value="TD-0")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- status: NOT_FOUND when a customer asks about a ticket the ticket service does not know
- verify: grpc_status(code="NOT_FOUND")
- arrange: body(field="ticket_id", value="TD-0")
- arrange: header(name="authorization", value="Bearer $CUSTOMER_TOKEN")
- status: UNAUTHENTICATED when the call carries no `authorization` metadata
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: body(field="ticket_id", value="TD-8")
- auth: PERMISSION_DENIED when a customer asks about another customer's ticket, because the ticket service refuses to show it
- fixture: sla-open-ticket category=ACCESS priority=NORMAL
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: body(field="ticket_id", value="@sla-open-ticket.id")
- arrange: header(name="authorization", value="Bearer $OTHER_CUSTOMER_TOKEN")
- code: `repo://zeta/sla/server/server.go::GetTicketSla` @1e64cdd522a8
- code: `repo://zeta/sla/server/server.go::ticketToProto` @1e64cdd522a8
- code: `repo://zeta/sla/server/server.go::timerToProto` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::GetTicketSla` @650d6c0ab401
- code: `repo://zeta/sla/service/service.go::group` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::Timers` @f0fdf89875ed
- code: `repo://zeta/sla/app/tickets.go::Get` @ecd18f695df0
- code: `repo://zeta/sla/app/tickets.go::Sync` @ecd18f695df0
- code: `repo://zeta/sla/app/seed.go::seedTimers` @e15b4e191b8e
- code: `repo://zeta/sla/app/commands.go::NewRootCmd` @7a2389cd89a4
- code: `repo://zeta/sla/handlers/clock.go::Handle` @1de12dafc6f6
- code: `repo://zeta/sla/handlers/escalate.go::Handle` @fff8a5bc7c20
- code: `repo://zeta/sla/service/events.go::Apply` @01f89197d22d
- code: `repo://zeta/sla/service/events.go::transition` @01f89197d22d
- code: `repo://zeta/sla/domain/timer.go::Remaining` @df4feb48c710
- code: `repo://zeta/sla/domain/calendar.go::AddBusinessMinutes` @742740a9adc4
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA timer](../concepts/sla-timer.md)
