story: none
date: 2026-11-19
elements: AuditEventRecord
sources: audit/domain/event.go::Translate, audit/handlers/ingest.go::Ingest.Handle, devtools/bootstrap/bootstrap.go

No call writes to the audit log. The ingest takes the events other services publish on the bus off its own queue and
writes one entry per event, under the event's id. A change of a ticket, a user or an asset is by the person the event
names, with the changed fields before and after. What a service does on its own, an SLA alert, a notification sent, a
report ready, is by `svc:<service>`. A notification is filed under the ticket or the asset it concerns, so it shows in
that object's history, and under itself only when it concerns neither. An entry keeps the moment the event says the
change happened, and the moment the bus took it when the event says none.
