story: none
date: 2026-11-19
elements: SyncSla, TicketRecord, CreateTicket, GetTicket
sources: repo://zeta/ticket/service/service.go, repo://zeta/sla/app/tickets.go

The ticket service stores the SLA clock but does not run it. The SLA service hears of every change, computes the due
times from its own policies and writes them back with SyncSla, a moment after the call that changed the ticket. Only a
service may write the clock, since a person who could would stop their own breach. The write is quiet: it moves
neither the ticket's last change time nor its history, so the queue's order and the audit trail show people's work.
The book compares the clock only in SyncSla's own answer; every other answer leaves it unread, because when the SLA
service's write lands is its own business.
