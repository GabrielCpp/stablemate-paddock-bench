story: none
date: 2026-11-19
elements: ScheduledReport, ReportResult
sources: reporting/app/commands.go::NewRootCmd

The service's program serves the gRPC calls, runs the scheduler as `handle scheduler`, and also carries operator commands run inside its container: `list` prints every schedule as JSON, `get` prints one schedule and its results, and `seed` writes nothing because admins make the schedules. None of them is reached by a user of the service. The book plays the gRPC calls and the scheduler only, and names these commands in the sources of the schedule and result records.
