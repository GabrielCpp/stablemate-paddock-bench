---
type: concept
slug: timer-lifecycle
title: Timer lifecycle
---
# Timer lifecycle

No rpc starts or moves an [SLA timer](sla-timer.md). The `sla-clock` process does it from the
`ticket.changed` events the ticket table's stream publishes, so a timer follows its ticket a few
seconds after the ticket changes. [GetTicketSla](../grpc/get-ticket-sla.md) reads the result.
After each event it applies, the process sends the ticket's SLA state back to the ticket
service: both due times, both breached flags and whether the ticket is paused.

## The first event of a ticket

The first event for a ticket that has no timers starts both of them, whatever the event's kind:

- Both timers start at the ticket's creation time, with the targets of the ticket's
  [SLA policy](sla-policy.md).
- Both copy the ticket's team, assignee and title.
- The response timer stops at once when the ticket's status is neither `open` nor `triaged`.
- The response timer also stops at once when an agent made the change. An agent here is any
  actor other than the ticket's customer, the seed and a service. So a ticket an agent opens on
  behalf of a customer starts with its response timer stopped.

A later `created` event for a ticket that already has timers changes nothing.

## Later events

Each later event moves each timer of the ticket:

- A move to `pending_customer` pauses the timer.
- A move to `resolved`, `closed` or `cancelled` stops the timer.
- A move to any other status resumes a paused timer. When the ticket leaves `resolved`, the
  resolution timer restarts first, keeping the minutes it already counted.
- The response timer stops when the ticket's new status is neither `open` nor `triaged`, or when
  an agent made the change. An agent's comment counts as a change.
- A change of category or priority retargets each timer that is not stopped to the policy of the
  new pair.
- The timers copy the ticket's team, assignee and title again.

So a stopped response timer never runs again, and a resolved ticket that reopens counts its
resolution time on from where it stopped. A timer save that loses a race with another save is
retried from the stored timer, up to four times.

- code: `repo://zeta/sla/handlers/clock.go::Handle` @1de12dafc6f6
- code: `repo://zeta/sla/service/events.go::Apply` @01f89197d22d
- code: `repo://zeta/sla/service/events.go::transition` @01f89197d22d
