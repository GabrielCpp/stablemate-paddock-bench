story: none
date: 2026-11-19
elements: CreateScheduledReport, ScheduledReport
sources: reporting/domain/report.go::ValidCron, reporting/domain/report.go::Due, reporting/domain/report.go::CronMatches

The service takes a cron of five fields, each made of digits, `*`, `/`, `-` and commas, and checks nothing more. A value past its range, such as minute 99, is kept and simply never matches, so such a schedule never fires. The scheduler reads the cron in UTC. Day of month and weekday must both match, unlike classic cron. A schedule fires once on the first matching minute after it was made or last fired, and after a long pause it looks back at most seven days.
