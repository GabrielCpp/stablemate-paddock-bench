---
type: screen
slug: admin-reports
title: Scheduled reports
---
# Scheduled reports

Reports the reporting service mails on a schedule: which report (`queue`, `workload` or `sla`),
the schedule as five cron fields, the recipients joined by `, ` and when it last ran (`never`
before its first run). Recipients are typed as one line, split on commas and spaces. Remove
deletes a schedule and answers `Schedule removed.` The second form mails one report at once and
answers `Report sent.`

Both forms name their report list `Report` and their recipients box `Recipients`, so neither can
be told apart from the other by a screen reader. This book types only the schedule, which has a
name of its own, and leaves the report kind at `queue`. Send one now mails the recipients
through the reporting service, a party off this stack's pages, so that act stays unchecked.

- route: /admin/reports
- requires:
  - [Signed-in admin](../../fixtures/portal-admin.md)
- params:
  - none
- code: `repo://gamma/apps/it-portal/src/routes/admin/reports/+page.svelte` @a60a5a39a273
- code: `repo://gamma/apps/it-portal/src/routes/admin/reports/+page.server.ts` @661f3366b6c4

## Components

### schedules-heading

- role: heading
- name: Scheduled reports
- verify: visible(locator="#schedules-heading")
- verify: title(equals="Scheduled reports")

### report-column

- role: columnheader
- name: Report
- verify: visible(locator="#report-column")

### schedule-cells

The cron schedule of each row, as code.

- selector: code
- fixture: portal-names
- role: none
- name: none
- verify: visible(locator="#schedule-cells", text="@portal-names.cron", count=0)
- keyboard: none, because the schedule is read rather than operated

### schedule-form-heading

- role: heading
- name: Schedule a report
- verify: visible(locator="#schedule-form-heading")

### schedule-cron

- role: textbox
- name: Schedule
- verify: visible(locator="#schedule-cron")

### schedule-button

- role: button
- name: Schedule
- verify: visible(locator="#schedule-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#schedule-button", activates="Enter")

### send-now-heading

- role: heading
- name: Send one now
- verify: visible(locator="#send-now-heading")

### form-error

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until a form action refuses
  - fixture: portal-admin
  - verify: hidden(locator="#form-error")

### form-notice

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#form-notice", count=0)
- keyboard: none, because the notice is read rather than operated
- states: absent until a form action answers
  - fixture: portal-admin
  - verify: hidden(locator="#form-notice")

## Interactions

### schedule-click

- on: [schedule-button](#schedule-button)
- trigger: click
- role: button
- name: Schedule
- fixture: portal-names
- keyboard: Enter in any box of the form submits it
- verify: focusable(locator="#schedule-button", activates="Enter")
- when: a cron schedule no other row holds is written
  - arrange: fill(locator="#schedule-cron", value="@portal-names.cron")
- does: the schedule is created and the page says so
  - verify: visible(locator="#form-notice", text="Schedule created.")
- does: the table lists the new schedule
  - verify: visible(locator="#schedule-cells", text="@portal-names.cron", count=1)
- code: `repo://gamma/apps/it-portal/src/routes/admin/reports/+page.server.ts::actions` @661f3366b6c4

### schedule-without-cron

- on: [schedule-button](#schedule-button)
- trigger: click
- role: button
- name: Schedule
- keyboard: Enter in any box of the form submits it
- verify: focusable(locator="#schedule-button", activates="Enter")
- when: the schedule holds only spaces
  - arrange: fill(locator="#schedule-cron", value="   ")
- extends: [schedule-click](#schedule-click)
- does: the portal refuses and says what a schedule is
  - verify: visible(locator="#form-error", text="Give a schedule as five cron fields.")
- code: `repo://gamma/apps/it-portal/src/routes/admin/reports/+page.server.ts::actions` @661f3366b6c4

## Screen states

### loaded

- fixture: portal-admin
- shows:
  - [schedules-heading](#schedules-heading)
  - [schedule-form-heading](#schedule-form-heading)
  - [schedule-button](#schedule-button)
  - [send-now-heading](#send-now-heading)
