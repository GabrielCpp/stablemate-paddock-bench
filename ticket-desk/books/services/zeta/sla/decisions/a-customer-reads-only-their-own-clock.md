story: none
date: 2026-11-19
elements: GetTicketSla, TicketSlaRecord
sources: sla/service/service.go::Service.GetTicketSla, sla/app/tickets.go::ticketClient.Get

Staff read the clock of any ticket. A customer reads the clock of their own tickets only, which is how a customer knows when to expect an answer. The SLA service keeps no owner on its timers: it asks the ticket service for the ticket as the customer, and passes the ticket service's refusal on, "you cannot read ticket <id>" or "ticket <id> not found". A ticket an agent opened on a customer's behalf is that customer's.
