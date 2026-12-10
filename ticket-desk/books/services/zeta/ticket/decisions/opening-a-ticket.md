story: none
date: 2026-11-19
elements: CreateTicket, ListMyTickets, TicketRecord
sources: repo://zeta/ticket/service/service.go, repo://zeta/ticket/domain/transitions.go

Anyone signed in opens a ticket for themself. A customer may choose low or normal priority and no more, so nobody
jumps the queue by their own word. An agent may open a ticket for a customer the user service knows; when that ticket
is critical it starts in progress, assigned to the agent and their team, because the agent on the phone is already
working it. The service numbers tickets TD-1, TD-2 and on from a counter, checks each asset the ticket names with the
asset service, and keeps attachment ids as sent. A customer's own list puts the tickets still being worked first.
