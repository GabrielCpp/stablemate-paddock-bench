---
type: concept
slug: escalation
title: Escalation
---
# Escalation

When a ticket's [SLA timer](sla-timer.md) breaches, the clock scan publishes `sla.breached`. The
`sla-escalate` process reads those events and may raise the ticket's priority one step, from
`low` to `normal`, `normal` to `high` or `high` to `critical`. It raises it only when all of
these hold:

- The ticket still exists. An event for a deleted ticket is dropped.
- The [SLA policy](sla-policy.md) for the ticket's current category and priority has
  `raise_priority` set.
- The ticket is not already `critical`.
- The ticket was never escalated before. The service records the first escalation of each
  ticket and never raises the same ticket twice, even when its other timer breaches later.

The raise is an ordinary priority update on the ticket service, so it retargets the ticket's
timers like any other priority change: see [timer lifecycle](timer-lifecycle.md).

- code: `repo://zeta/sla/handlers/escalate.go::Handle` @fff8a5bc7c20
- code: `repo://zeta/sla/service/events.go::Escalate` @01f89197d22d
- code: `repo://zeta/sla/store/store.go::MarkEscalated` @f0fdf89875ed
