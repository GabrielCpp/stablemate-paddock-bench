---
type: rpc
slug: list-at-risk
title: list-at-risk
---
# list-at-risk

ListAtRisk answers the running [SLA timers](../concepts/sla-timer.md) that have at most a given
number of business minutes left, so an agent sees what is about to breach. Each running timer is
its own row, so a ticket whose two timers both qualify appears twice. A paused or stopped timer
never appears. A timer already past its due time has negative minutes left, so it always
qualifies.

The request reads two fields:

- `within_minutes`: the most business minutes a timer may have left. A value of 0 or less means
  60.
- `team_id`: when set, only the timers of that team's tickets.

Each row of `tickets` holds:

- `sla`: the ticket's whole `TicketSla`, as [GetTicketSla](get-ticket-sla.md) answers it.
- `timer`: `response` or `resolution`, the timer that qualified.
- `due`: that timer's due time, an RFC 3339 time in UTC.
- `remainingMinutes`: that timer's business minutes left, spelt as a string.

The rows are sorted by due time, the earliest first. An empty answer is `{}`. The claims below read
only the two tickets of a made-up team that the [sla-team-at-risk](../fixtures/sla-team-at-risk.md) fixture
creates. Each has one running resolution timer: 960 minutes for the `normal` ticket and 2400 for
the `low` one, less the few minutes since the fixture ran.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/ListAtRisk
- streaming: unary
- request:
  - body: `ListAtRiskRequest` with `within_minutes` and `team_id`
  - notes: the `authorization` metadata carries `Bearer <token>` for an agent or an admin
- response:
  - body: `ListAtRiskResponse` with `tickets`, a list of `AtRiskTicket` rows
  - field: `tickets[].sla`, `tickets[].timer`, `tickets[].due`, `tickets[].remainingMinutes`
- fixture: sla-team-at-risk
- does: answers both of the team's running timers when the limit covers them, the earlier due first
- verify: grpc_status(code="OK")
- verify: count(subject="$.tickets", equals=2)
- verify: json_path(path="tickets[0].sla.ticketId", equals="@sla-team-at-risk.normal_id")
- verify: json_path(path="tickets[0].timer", equals="resolution")
- verify: json_path(path="tickets[0].remainingMinutes", matches="^9[0-9]{2}$")
- verify: json_path(path="tickets[0].sla.teamId", equals="@sla-team-at-risk.team")
- verify: json_path(path="tickets[1].sla.ticketId", equals="@sla-team-at-risk.low_id")
- verify: json_path(path="tickets[1].due", matches="^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]+)?Z$")
- arrange: body(field="within_minutes", value=3000)
- arrange: body(field="team_id", value="@sla-team-at-risk.team")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: leaves out a timer with more minutes left than the limit, so a 1000-minute limit keeps the 960-minute timer and drops the 2400-minute one
- verify: grpc_status(code="OK")
- verify: count(subject="$.tickets", equals=1)
- verify: json_path(path="tickets[0].sla.ticketId", equals="@sla-team-at-risk.normal_id")
- arrange: body(field="within_minutes", value=1000)
- arrange: body(field="team_id", value="@sla-team-at-risk.team")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: reads a limit of 0 as 60 minutes and answers `{}` when no running timer of the team is that close
- verify: grpc_status(code="OK")
- verify: json_path(path="tickets", absent=True)
- arrange: body(field="within_minutes", value=0)
- arrange: body(field="team_id", value="@sla-team-at-risk.team")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- auth: PERMISSION_DENIED when the caller is a customer
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: body(field="within_minutes", value=3000)
- arrange: header(name="authorization", value="Bearer $CUSTOMER_TOKEN")
- code: `repo://zeta/sla/server/server.go::ListAtRisk` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::ListAtRisk` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::ActiveTimers` @f0fdf89875ed
- code: `repo://zeta/sla/domain/calendar.go::BusinessMinutesBetween` @742740a9adc4
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA timer](../concepts/sla-timer.md)
