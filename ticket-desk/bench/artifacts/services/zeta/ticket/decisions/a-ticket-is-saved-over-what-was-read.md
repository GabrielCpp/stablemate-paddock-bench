story: none
date: 2026-12-22
elements: SaveOver, MoveTicket, ReopenTicket, AddComment
status: accepted

A change to a ticket is refused with "the record changed, retry" when the ticket was saved between the read
and the write. The deadline worker saves a ticket shortly after each change of its status, so an agent who
makes two quick changes can be refused although nobody else touched the ticket. The refusal names its own
remedy, so the fixtures send the same move again until it goes through. Waiting for the worker was rejected,
because a ticket shows no sign of the worker's last save.
