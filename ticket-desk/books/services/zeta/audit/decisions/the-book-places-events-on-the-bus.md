story: none
date: 2026-11-19
elements: AuditEventRecord, ListAuditEvents, GetAuditEvent

No book under this root holds the ticket, user, asset, SLA, notifications or reporting service yet, so the audit book
cannot ask them to act. The surface places each event on the `ticket-desk` bus itself, with the bus's own PutEvents
call and the detail its emitter builds, and learns the entry's id from the id the bus gives the event. The other
consumers of the bus hear these events too: a placed ticket change reaches the SLA, knowledge and notifications
services, about a ticket no service stores. The book keeps their effect small: every ticket it names is closed in the
event's snapshot, and no event names a standing account as a recipient.

Every object and actor a step names carries a tail the book writes, new for each world the surface starts, so a list
asked about it holds only the events of that world, whatever earlier runs left in the log.
