story: none
date: 2026-11-19
elements: GetTicket, ListComments, AddComment, AddWatcher, RemoveWatcher, ReopenTicket
sources: repo://zeta/ticket/domain/transitions.go

A ticket is read by staff, its customer, its assignee and the people it names as watchers, and by nobody else. The
service first finds the ticket and then asks whether the caller may read it, so a stranger learns that a ticket exists
but not what it says. Speaking on a ticket is narrower than reading it: a watcher follows along and cannot comment.
A reader may add or remove only herself as a watcher; the desk manages anyone the user service knows.
