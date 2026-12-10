---
type: concept
slug: sla-deadlines
title: Service-level deadlines
---
# Service-level deadlines

Each ticket carries two deadlines the desk promises to meet: the first response and the
resolution. The [ticket page](../gui/screens/ticket.md) shows each as a chip, "First response"
and "Resolution", followed by one of these texts:

| Text | When |
| --- | --- |
| `no deadline` | the ticket has no such deadline |
| `met` | the deadline's clock stopped because the desk met it |
| `paused, <duration> left` | the clock is paused, as while the desk waits for the customer |
| `breached <duration> ago` | the deadline passed, or the desk marked it breached |
| `due in <duration>` | otherwise |

A duration reads `<m> min` under an hour, `<h> h` or `<h> h <m> min` under two days, and `<d> d`
from two days on. The chips count down once every thirty seconds while the page is open. The
page reads the timers from the SLA service and falls back to the deadlines stored on the ticket
when that service does not answer.

With `PUBLIC_SHOW_SLA_COUNTDOWN=true` in the app's environment, the resolution chip shows a
clock instead, `HH:MM:SS` to the deadline, ticking every second, and `--:--:--` without a
deadline. The local stack leaves it unset.
