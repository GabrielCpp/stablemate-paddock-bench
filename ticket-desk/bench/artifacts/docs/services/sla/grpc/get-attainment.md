---
type: rpc
slug: get-attainment
title: get-attainment
---
# get-attainment

GetAttainment counts, per team, how many [SLA timers](../concepts/sla-timer.md) met their target
and how many missed it, over a window of time. It counts only stopped timers whose stop time falls
inside the window, both ends included. A timer counts as missed when it breached or when it
consumed more minutes than its target, and as met otherwise. A ticket with no team counts under
the team id `unassigned`.

The request reads four fields:

- `team_id`: when set, only that team's row. `unassigned` selects the tickets with no team.
- `period`: `day` for the last day, `month` for the last 30 days, and `week` for the last 7 days.
  Any other value, the empty one included, means `week`.
- `from`: when set, the window starts there and the row's period reads `custom`.
- `to`: when set, the window ends there and the row's period reads `custom`. Otherwise it ends now.

Each row of `teams` holds `teamId`, `period`, `responseMet`, `responseBreached`, `resolutionMet`,
`resolutionBreached`, `avgResponseMinutes` and `avgResolutionMinutes`. An average is the mean of
the consumed business minutes of the counted timers of that kind. The rows are sorted by team id,
a count or an average of zero is left out, and an answer with no row is `{}`.

The claims below read the made-up team of the [sla-team-resolved](../fixtures/sla-team-resolved.md)
fixture, whose one ticket stopped both timers within its targets moments before.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/GetAttainment
- streaming: unary
- request:
  - body: `GetAttainmentRequest` with `team_id`, `period`, `from` and `to`; `from` and `to` are RFC 3339 times
  - notes: the `authorization` metadata carries `Bearer <token>` for an agent or an admin
- response:
  - body: `GetAttainmentResponse` with `teams`, a list of `TeamAttainment` rows
- fixture: sla-team-resolved
- does: counts the team's met response and resolution over the last week when no period is given
- verify: grpc_status(code="OK")
- verify: count(subject="$.teams", equals=1)
- verify: json_path(path="teams[0].teamId", equals="@sla-team-resolved.team")
- verify: json_path(path="teams[0].period", equals="week")
- verify: json_path(path="teams[0].responseMet", equals=1)
- verify: json_path(path="teams[0].resolutionMet", equals=1)
- verify: json_path(path="teams[0].responseBreached", absent=True)
- verify: json_path(path="teams[0].resolutionBreached", absent=True)
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: labels the row `day` and counts the last day when the period is `day`
- verify: grpc_status(code="OK")
- verify: json_path(path="teams[0].period", equals="day")
- verify: json_path(path="teams[0].resolutionMet", equals=1)
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: body(field="period", value="day")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: labels the row `month` when the period is `month`
- verify: grpc_status(code="OK")
- verify: json_path(path="teams[0].period", equals="month")
- verify: json_path(path="teams[0].responseMet", equals=1)
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: body(field="period", value="month")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: reads a period it does not know as `week`
- verify: grpc_status(code="OK")
- verify: json_path(path="teams[0].period", equals="week")
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: body(field="period", value="fortnight")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: labels the row `custom` and starts the window at `from` when `from` is given
- verify: grpc_status(code="OK")
- verify: json_path(path="teams[0].period", equals="custom")
- verify: json_path(path="teams[0].resolutionMet", equals=1)
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: body(field="from", value="2000-01-01T00:00:00Z")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers `{}` when the window ends at `to` before the team's timers stopped
- verify: grpc_status(code="OK")
- verify: json_path(path="teams", absent=True)
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: body(field="from", value="2000-01-01T00:00:00Z")
- arrange: body(field="to", value="2000-01-02T00:00:00Z")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: answers `{}` when the window starts at `from` after the team's timers stopped
- verify: grpc_status(code="OK")
- verify: json_path(path="teams", absent=True)
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: body(field="from", value="2099-01-01T00:00:00Z")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- does: counts a ticket with no team under the team id `unassigned`
- fixture: sla-agent-opened-ticket
- verify: grpc_status(code="OK")
- verify: count(subject="$.teams", equals=1)
- verify: json_path(path="teams[0].teamId", equals="unassigned")
- arrange: body(field="team_id", value="unassigned")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- auth: PERMISSION_DENIED when the caller is a customer
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: body(field="team_id", value="@sla-team-resolved.team")
- arrange: header(name="authorization", value="Bearer $CUSTOMER_TOKEN")
- code: `repo://zeta/sla/server/server.go::GetAttainment` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::GetAttainment` @650d6c0ab401
- code: `repo://zeta/sla/service/service.go::periodWindow` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::AllTimers` @f0fdf89875ed
- code: `repo://zeta/sla/domain/timer.go::Missed` @df4feb48c710
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA timer](../concepts/sla-timer.md)
