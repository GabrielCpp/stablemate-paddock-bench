---
type: concept
slug: sla-timer
title: SLA timer
---
# SLA timer

Each ticket runs two timers. The response timer measures how long the desk takes to answer the
customer. The resolution timer measures how long the desk takes to resolve the ticket. Both
count [business minutes](business-calendar.md) against a target that the ticket's
[SLA policy](sla-policy.md) sets. [Timer lifecycle](timer-lifecycle.md) says which ticket change
moves a timer. [GetTicketSla](../grpc/get-ticket-sla.md) answers both timers of a ticket,
[ListAtRisk](../grpc/list-at-risk.md) answers the running timers close to their due time, and
[GetAttainment](../grpc/get-attainment.md) counts the stopped ones.

## States

A timer is in one of three states:

- **running**: `running` is true and `stopped` is false. Business minutes count.
- **paused**: `running` and `stopped` are both false. Nothing counts. Only the resolution timer
  pauses, while the ticket waits on the customer.
- **stopped**: `stopped` is true and `running` is false. The timer is done, and `stopped_at` holds
  when it stopped.

A ticket is `paused` when its resolution timer is paused.

## What a timer keeps

- `target_minutes`: the target from the policy.
- consumed minutes: the business minutes counted before the timer last started or resumed.
- since: when the timer last started or resumed.
- `due`: since plus the business minutes the target still leaves. A paused or stopped timer keeps
  the due time it had.
- the warning time: since plus the business minutes left before 80 percent of the target, with
  the 80 percent rounded down to a whole minute.
- `warned` and `breached`: set once by the clock scan, never cleared.
- the ticket's team, assignee and title, copied from the ticket.

`remaining_minutes` is the target minus the consumed minutes, plus, for a running timer, the
business minutes since it last started. It goes negative once a running timer is past its due
time.

## Moves

- **pause** adds the business minutes since the last start to the consumed minutes and clears
  `running`. It moves only a running timer.
- **resume** sets `running`, starts counting from now and recomputes the due time and the warning
  time. It moves only a paused timer.
- **stop** adds the business minutes since the last start when the timer was running, then sets
  `stopped` and `stopped_at`. A stopped timer does not stop again, so `stopped_at` keeps the first
  stop.
- **restart** clears `stopped` and `stopped_at`, sets `running` and starts counting from now. The
  consumed minutes stay.
- **retarget** sets a new target. A running timer first adds the business minutes since its last
  start, then starts counting from now. A timer that is not stopped gets a new due time.

## The clock scan

The `sla-clock` process scans every running timer once a minute. A timer whose due time has
come, and that is not yet breached, gets `breached` and `warned` and publishes `sla.breached`. A
timer whose warning time has come, and that is not yet warned, gets `warned` and publishes
`sla.breach_warning`. A timer takes at most one of the two per scan. The scan then sends the
ticket's new SLA state to the ticket service.

A stopped timer counts as **missed** when it breached or when its consumed minutes exceed its
target. Otherwise it counts as **met**.

- code: `repo://zeta/sla/domain/timer.go::Timer` @df4feb48c710
- code: `repo://zeta/sla/domain/timer.go::Check` @df4feb48c710
- code: `repo://zeta/sla/service/events.go::Tick` @01f89197d22d
