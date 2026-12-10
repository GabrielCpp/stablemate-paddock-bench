story: none
date: 2026-11-19
elements: GetQueueReport, GetAgentWorkload, GetSlaReport
sources: reporting/service/service.go::Service.caller

A report counts every customer's tickets, every agent's load and every team's timers, so only the desk's own staff read one. The service asks the user service who the caller is and turns a customer away with "reports are for IT staff". An agent and an admin are both staff, and the scheduler's service token counts as staff too.
