---
type: flow
slug: schedule-a-report
title: Schedule a report
---
# Schedule a report

An admin schedules the queue report.

- fixture: portal-admin
- fixture: portal-names
- start: an admin may open Scheduled reports and its schedule form
- verify: visible(locator="../gui/screens/admin-reports.md#schedule-form-heading")
- steps:
  - [Users and roles loaded](../gui/screens/admin-users.md#loaded)
  - [Open Scheduled reports](../gui/screens/admin-users.md#open-scheduled-reports)
  - [Schedule](../gui/screens/admin-reports.md#schedule-click)
  - [Scheduled reports loaded](../gui/screens/admin-reports.md#loaded)
- end: the reloaded table lists the new schedule
- verify: visible(locator="../gui/screens/admin-reports.md#schedule-cells", text="@portal-names.cron", count=1)
