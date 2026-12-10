story: none
date: 2026-11-19
elements: Escalates, Warn, Breach, TicketSlaRecord
sources: sla/service/events.go::Service.Tick, sla/service/events.go::Service.Escalate, sla/domain/timer.go::Timer.Check, sla/store/store.go::Store.MarkEscalated

The clock scans the running timers once a minute. A timer past four fifths of its target is warned once, and one past its due time breaches once; each is announced on the bus, as `sla.breach_warning` and `sla.breached`.

A breach raises the ticket's priority one step, when its policy says so. The escalation handler marks the ticket the first time, so a second breach raises nothing more, and a critical ticket has nowhere to go. The ticket service announces the new priority and the timers still going take its targets.

No call of the product moves time, so the book reaches a warning or a breach in two steps. The surface writes the warning or due time of one timer an hour back, into the service's own table. Then a step carries the clocked action and sends nothing, and the run reads the clock until the scan has landed. A scan comes once a minute, and the run reads every ticket of the journey a thousand times, so the journey that waits on the clock opens three tickets. The run cannot tap the bus without `boto3`, so the two announcements count as unproven.
