---
type: flow
slug: run-reports
title: Run the reports for a period
---
# Run the reports for a period

An agent opens the reports from the queue and runs them for January 2026. The walk changes
nothing.

- fixture: portal-agent
- start: an agent may open the reports
- verify: visible(locator="../gui/screens/reports.md#run-reports")
- steps:
  - [Queue loaded](../gui/screens/queue.md#loaded)
  - [Open the reports](../gui/screens/queue.md#open-reports)
  - [Run for January](../gui/screens/reports.md#run-for-a-period)
  - [Reports loaded](../gui/screens/reports.md#loaded)
- end: the reports read the chosen period from the address
- verify: value(locator="../gui/screens/reports.md#to-date", equals="2026-01-31")
