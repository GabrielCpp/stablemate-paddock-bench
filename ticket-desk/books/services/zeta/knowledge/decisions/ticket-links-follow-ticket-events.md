story: none
date: 2026-11-19
elements: ListArticleTickets, TicketLinkRecord, ArticleRecord, TicketRef
sources: knowledge/handlers/links.go::Links.Handle, knowledge/store/store.go::Store.Link, knowledge/store/store.go::Store.Unlink

The knowledge service never asks the ticket service which articles a ticket cites. It hears every change of the
ticket table and keeps its own links: a new ticket links each article it cites, and a change to a ticket's articles
links the new ones and unlinks the ones dropped. A link is kept once, so an event heard twice changes nothing, and
`linked_tickets` counts the links an article holds now. An article id that names no article is skipped. In a play,
the book hands the event straight to the knowledge service's queue: on the bus, the SLA, notification and audit
services would also act on a ticket that does not exist.
