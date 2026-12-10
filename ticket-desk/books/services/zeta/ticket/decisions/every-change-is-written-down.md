story: none
date: 2026-11-19
elements: ListHistory, HistoryRecord, UpdateTicket
sources: repo://zeta/ticket/service/service.go, repo://zeta/internal/changes/changes.go

Every save writes one history entry per stored field whose text changed, fields in name order, with who changed it.
An enum is written by its lower-case name and a list sorted and joined by commas, so the trail reads the same whatever
order a caller sent. The SLA clock, the resolution time and the bookkeeping keys are left out. An edit writes exactly
the fields its mask names, so a list can be cleared, and without a mask each field sent non-empty; an edit cannot
write a status, which moves only along the desk's path.
