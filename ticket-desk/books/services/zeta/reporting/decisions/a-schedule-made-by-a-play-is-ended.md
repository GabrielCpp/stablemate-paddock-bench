story: none
date: 2026-11-19
elements: ScheduledReport, CreateScheduledReport
sources: reporting/service/service.go::Service.RunDue, reporting/handlers/scheduler.go::Scheduler.Run

A schedule keeps acting for as long as it is kept: the scheduler produces its report and tells its recipients each time its minute comes round. So every schedule a play makes fires on New Year's morning and never while the play lasts. The scheduler ticks once a minute, so a schedule set for the coming minute fires up to two minutes after it is made, longer than a play waits for an effect to land. The book states the firing as a clocked action and leaves `last_run_at` unseen. The surface drops each schedule the run made, through the service's own call, before the next cell and when the run stops. It drops nothing it did not make.
