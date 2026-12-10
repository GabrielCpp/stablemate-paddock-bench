story: none
date: 2026-11-19
elements: TransitionTicket, ReopenTicket, CancelTicket, AssignTicket, TicketRecord
sources: repo://zeta/ticket/domain/transitions.go, repo://zeta/ticket/handlers/autoclose.go

A ticket moves forward along one path: open, triaged, in progress, pending customer, resolved, closed. Assigning an
open ticket triages it. An agent may skip triage and start an open ticket at once, and may resolve straight from
pending customer when the customer's answer was the fix. Backward moves are not transitions: only the customer reopens,
and only a resolved ticket within seven days of its resolution, because reopening says the fix did not hold. A closed
or cancelled ticket is finished: it takes no comment, no assignee and no move, and a customer with more to say opens a
new one. Three days after a resolution the autoclose worker closes the ticket on the customer's behalf.
