story: none
date: 2026-11-19
elements: ListAuditEvents, GetAuditEvent, ExportAuditEvents
sources: audit/service/service.go::Service.admin, internal/userdir/userdir.go::Caller.IsAdmin

The audit log holds what every person and every service did to tickets, users and assets, with the values before and
after each change. Every call of the service therefore asks the user service who the caller is and lets only an admin,
or another service holding the service token, read the log. A customer or an agent is refused with "only an admin
reads the audit log", and a call without a token never reaches the check.
