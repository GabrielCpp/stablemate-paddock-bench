story: none
date: 2026-11-19
elements: ListScheduledReports, CreateScheduledReport, DeleteScheduledReport, RunReport
sources: reporting/service/service.go::Service.caller

A schedule or a run sends a report to people, so only an admin starts, lists or drops one. An agent reads every report and still hears "only an admin manages reports" here. The admin check comes before the staff check, so a customer hears the admin message too. The list holds every admin's schedules, whoever made them, oldest first.
