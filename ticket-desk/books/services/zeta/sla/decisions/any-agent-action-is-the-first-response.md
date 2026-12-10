story: none
date: 2026-11-19
elements: TicketSlaRecord, GetTicketSla, Opens, HandsToTeam, Answers, Moves, Reprioritises
sources: sla/service/events.go::Service.agentAction, sla/service/events.go::Service.respondsNow, sla/domain/timer.go::StopsResponse

The response timer measures how long a customer waits for the desk to act on their ticket. Any change an agent makes counts: a comment, a hand-over to a team, a move, a new priority. So does a ticket an agent opens on the customer's behalf, since the agent has already spoken to them, and any status past open and triaged. The customer's own changes and the services' changes never stop it.

Once stopped, the response timer stays stopped. A reopened ticket was answered already, so only its resolution timer starts again.
