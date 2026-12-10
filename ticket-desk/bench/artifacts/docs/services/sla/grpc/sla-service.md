---
type: grpc-server
slug: sla-service
title: SLA service
---
# SLA service

The SLA service keeps the service-level targets of the IT desk and the two timers each ticket
runs against them. An admin edits the [SLA policies](../concepts/sla-policy.md), which set how
many business minutes the desk has to answer a ticket and to resolve it. Each ticket carries a
response timer and a resolution timer, described in [SLA timer](../concepts/sla-timer.md). The
timers count [business minutes](../concepts/business-calendar.md), and the service starts and
moves them from the ticket's own changes, as [timer lifecycle](../concepts/timer-lifecycle.md)
explains. A breach can raise the ticket's priority, as [escalation](../concepts/escalation.md)
explains. Agents read the timers of one ticket, the tickets about to breach and the attainment
of each team. A customer reads the timers of a ticket of their own.

Every call carries an OIDC token as `authorization: Bearer <token>` metadata. A call without one
ends with `UNAUTHENTICATED`. The service asks the user service for the caller's role, so an
account's role decides what it may call: see [caller roles](../concepts/caller-roles.md). The
[runbook](../ops/sla-local.md) brings the service up with everything it calls.

- code: `repo://zeta/sla/app/container.go::ServeRunner` @e54dc298d68d
- code: `repo://zeta/sla/server/server.go::Register` @1e64cdd522a8
- contract: `repo://zeta/proto/sla/`
- detail: [caller roles](../concepts/caller-roles.md)
- serves: sla.v1.SlaService
- entry-url: grpc://localhost:50055

## RPCs

- [list-policies](list-policies.md)
- [get-policy](get-policy.md)
- [upsert-policy](upsert-policy.md)
- [delete-policy](delete-policy.md)
- [get-ticket-sla](get-ticket-sla.md)
- [list-at-risk](list-at-risk.md)
- [get-attainment](get-attainment.md)
