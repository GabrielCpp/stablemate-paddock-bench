story: none
date: 2026-11-19
elements: Opens, HandsToTeam, Answers, Moves, Replies, Reopens, Reprioritises, Cancels, Escalates, TicketSlaRecord
sources: sla/handlers/clock.go::Clock.Handle, sla/handlers/escalate.go::Escalate.Handle, sla/app/commands.go::NewRootCmd, sla/app/seed.go::Container.Seed

The SLA service stores timers and policies and nothing of the ticket. Every timer starts and moves because the ticket service announced a change on the bus. No book of the ticket service lives under this root, so the surface makes each change with the ticket service's own call, as the account the story names, and the run reads the clock until the change has landed. The model keeps the ticket's category, priority, status and customer only as the ticket service last announced them, to know which policy applies and who may read the clock. A ticket the play opens is cancelled before the next cell, so none of them breaches hours later and pages a team.

A ticket's clock is read only for tickets the play opened, so the model keeps no seeded timer: those have aged since the seed. The program also carries operator commands run inside its container: `seed` writes the policies and the timers of the sample tickets, `get`, `timers` and `list` print rows as JSON. None of them is reached by a user of the service. The book names them in the sources of the records they write and of the calls the `serve` command starts.

The service declares `sla.breach_warning` on its warning but does not list it among the events of its book: only the notifications service hears it, and no book of that service lives under this root.
