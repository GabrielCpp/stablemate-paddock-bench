# Where the source and the app disagree

## 1. An empty ticket id reads a pair of timers that belong to no ticket

- Step: `GetTicketSla` by Alex with `ticket_id` left out, an input class of the targeted run.
- Source: `GetTicketSla` reads the timers filed under the ticket id it is given and answers `no SLA timers for <id>`
  when there are none. No ticket has an empty id, so the intent is that refusal.
- App did: answered OK with a response timer stopped at once and a resolution timer running on 480 and 2400 minutes,
  the default targets. The `sla-clock` log shows why: as the stack was seeded, the bus carried `ticket.changed` events
  whose `ticket_id` was empty, and `Service.apply` started timers for them before `Service.Sync` failed with
  `ticket  not found`. `Service.start` never checks that the event names a ticket.
- Classification: app wrong. The model keeps the refusal, and `ReadClock` declares the wrong answer as a `Defect` over it.
  The input class `ticket_id wrong kind` meets it too: the only id of another kind the play holds is the empty team
  id of a ticket in no team.
