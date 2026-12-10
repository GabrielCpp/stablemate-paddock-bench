story: none
date: 2026-11-19
elements: UpdateTicket, AssignTicket, TransitionTicket, CancelTicket, LinkAsset, UnlinkAsset, LinkArticle, ListTickets, SearchTickets, GetQueueSummary, ListHistory
sources: repo://zeta/ticket/service/service.go, repo://zeta/ticket/service/queries.go

Editing a ticket, assigning it, moving it, cancelling it, linking assets and articles, reading the whole queue and
reading a ticket's history are the desk's work. The service checks the caller's role before it reads the ticket, so a
customer is told "this action is for agents" even about a ticket that does not exist. A customer speaks on her own
ticket through comments and reopens it when a fix did not hold; everything else is done for her by an agent.
