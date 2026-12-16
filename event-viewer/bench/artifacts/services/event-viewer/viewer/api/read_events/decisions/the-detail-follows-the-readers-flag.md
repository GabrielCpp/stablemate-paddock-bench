story: none
date: 2026-12-03
elements: ReadEvents, DetailFollowsTheReadersFlag, StoreEvent

The list shows each event's detail only to a reader the flag `show-event-detail` is on for. The API asks the flag service
for the reader's key on every read, so a change shows on the next read and needs no restart. The key is the email the
sign-in token carries, which is why the play makes each reader a new account with an email of its own.

The event's id is the one the bus gives it. The book cannot write that id ahead, so it learns it from the bus when the
play puts the event on, and the list comparison keeps the entry by it.

The book keeps the timestamp the handler stamps out of the comparison, since it reads the handler's own clock.
