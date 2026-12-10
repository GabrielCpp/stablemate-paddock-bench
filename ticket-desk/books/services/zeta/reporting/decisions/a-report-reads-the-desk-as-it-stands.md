story: none
date: 2026-11-19
elements: GetQueueReport, GetAgentWorkload, GetSlaReport
sources: reporting/service/service.go::Service.period, reporting/app/source.go::source.Created, reporting/app/source.go::source.Active, reporting/app/source.go::source.Attainment

The reporting service stores no ticket, agent or timer. Each report is read off the ticket, user and SLA services at the moment it is asked for, with the caller's own token. A window left out ends now and starts thirty days before its end, and a start after the end counts nothing. The book cannot own what the shared environment holds, so it compares the counts only for windows from before the desk opened, which count nothing, and judges the rest by claims every reading must hold: the breakdowns add up to the total, agents are listed once each in id order and each holds active work, teams are listed once each.
