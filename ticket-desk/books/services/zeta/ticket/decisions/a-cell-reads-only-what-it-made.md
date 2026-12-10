story: none
date: 2026-11-19
elements: ListTickets, SearchTickets, ListMyTickets, GetQueueSummary
sources: repo://zeta/ticket/service/queries.go

The stack is shared and never wiped, so the queue holds every ticket other people and earlier runs opened. A cell
files its tickets under a tag minted for the run and asks the queue and the search for that tag; the book compares only
the tickets it opened, never a count or whether another page exists. A customer's own list is read only while her
ticket is still being worked: a finished ticket sorts behind every unfinished one the standing account holds, past
the page a cell can read. The queue's counts are read for their shape alone.
