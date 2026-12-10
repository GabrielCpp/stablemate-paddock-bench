story: none
date: 2026-11-19
elements: UpdateTicket, AssignTicket, TransitionTicket, ReopenTicket, CancelTicket, AddComment, AddWatcher, RemoveWatcher, LinkAsset, UnlinkAsset, LinkArticle, SyncSla
sources: repo://zeta/ticket/store/store.go, repo://zeta/internal/store/table.go

The service saves a ticket only over the version it read. The SLA service writes its clock onto a ticket a moment
after every change, so a person's save now and then lands between the SLA service's read and its write and is refused
with "the record changed, retry", having written nothing. The book's surface does what the message asks and sends the
same call again, a few times at most, as any client of the service must. The book still counts the refusal against
the app, DISAGREEMENTS.md entry 1: the clock write touches nothing the person changed.
