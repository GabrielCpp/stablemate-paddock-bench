story: none
date: 2026-11-19
elements: GetAuditEvent
sources: audit/service/service.go::Service.Get

The log is stored by the object an event is about, so one event is read by naming that object and the event's id.
The same id named under another object is not found.
