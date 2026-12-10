story: none
date: 2026-11-19
elements: ListAuditEvents, ExportAuditEvents
sources: audit/service/service.go::Service.Find, audit/store/store.go::Store.Between

A list reads the history of one object, named by its kind and its id, or the trail of one actor, at any age, because
each has an index of its own. Any other list walks the log a day at a time, so it reads a window: seven days up to
now unless the call bounds it with from and to. The export reads the same window. The other filters then keep the
events that match each one given, and the events come oldest first, a page of 25 unless the call asks for up to 100.
