story: none
date: 2026-11-19
elements: TicketSlaRecord, GetTicketSla, ListAtRisk, GetAttainment, Moves, Replies, Reopens, Cancels
sources: sla/service/events.go::Service.transition, sla/domain/timer.go::Timer.Pause, sla/domain/timer.go::Timer.Resume, sla/domain/timer.go::Timer.Restart

The desk is not held to a fix while it waits for the customer. A ticket moved to pending_customer pauses every timer still running, and the clock says the ticket is paused. When the customer writes back, the ticket goes back into progress and the timers resume where they stopped counting. A paused timer is never at risk.

A resolved, closed or cancelled ticket stops both timers, and they count in the team's attainment from the moment they stopped. A resolved ticket the customer reopens restarts its resolution timer and leaves the figures until it stops again.
