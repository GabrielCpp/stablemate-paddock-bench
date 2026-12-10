---
type: concept
slug: sla-timers
title: SLA timers
---
# SLA timers

Each ticket has two deadlines, set from the [SLA policy](../gui/screens/admin-sla.md) of its
category and priority: the first response and the resolution. The SLA service runs them. The
[ticket page](../gui/screens/ticket.md) shows both, and the [queue](../gui/screens/queue.md)
shows the resolution deadline of each row and the tickets at risk.

## What a timer shows

- due, with the time left, while it runs;
- breached, once the deadline passed before the timer stopped;
- paused, while the ticket waits on the customer;
- stopped, once the ticket is resolved or later, for the queue's resolution column.

The queue's at-risk strip lists every timer due within the next 120 minutes.

## On a breach

A policy may tell the team lead, raise the ticket's priority, or both. The Escalation column of
the policy table reads `tell the lead`, `raise priority`, both, or nothing.

## Reports

The [reports page](../gui/screens/reports.md) counts, per team, the deadlines met and breached in
the period, and shows the share met as a whole percent, or `none due` when none fell in it.
