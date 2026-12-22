# Report

A Report counts the tickets, the work and the deadlines of the desk over a period.

An agent opens "Reports" to see how the desk did. An admin can also have a report sent on a schedule, or send one now. This page covers reading a period and sending reports.

## Feature

The page shows three parts under the dates "From" and "To", for the last 30 days at first.

"Queue" counts the tickets opened in the period by status, category, priority and team. "Workload" lists each agent with open and in progress tickets as they are now, and the median age. "SLA attainment" shows per team the deadlines met and missed and the average times.

A period and a schedule hold these values.

```text
from        the first day
to          the last day
kind        which report
cron        when it is sent
recipients  who receives it
schedule    one row of the schedules
```

## Contract

A period runs from the first day through the last day, both included.

### `run`

Counts the chosen period.

For the agent.

- `from`, `to`: the first and last day.

Returns the three parts and a line with the number of tickets. A part with nothing reads "Nothing", "Nobody has open work." or "No deadlines fell in the period."

#### Failure modes

- When the reporting service is down: an error page shows a number and the reason.
- When the team names cannot be read: the report shows without them.

### `schedule`

Sends one kind of report again and again.

For the admin.

- `kind`: queue, workload or sla.
- `cron`: five fields of minute, hour, day, month and weekday, read in UTC.
- `recipients`: who receives it, separated by commas or spaces.

Returns "Schedule created." and a row with the last run, "never" at first.

#### Failure modes

- When no schedule is given: the page reads "Give a schedule as five cron fields."
- When a field is missing or out of range: the schedule is refused with the reason.

### `send_now`

Sends one report at once.

For the admin.

- `kind`, `recipients`: as for a schedule. With no recipient, the admin receives it.

Returns "Report sent."

#### Failure modes

- When the reporting service is down: the page shows the reason.

### `remove_schedule`

Stops a scheduled report.

For the admin.

- `schedule`: the row.

Returns "Schedule removed." and the row is gone.

#### Failure modes

- When the schedule is already gone: the page shows the reason.

## Never knows

A Report counts what the desk did. It never knows why a number is high or low. That belongs to the person who reads it.
