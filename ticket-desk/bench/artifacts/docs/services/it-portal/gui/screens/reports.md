---
type: screen
slug: reports
title: Reports
---
# Reports

Three reports over one period: the tickets opened in it by status, category, priority and team;
each agent's open workload; and each team's SLA attainment. The period defaults to the 30 days
before today through tomorrow, and the two date boxes always show the period the page used.
Attainment is the share of deadlines met among the deadlines that fell in the period, rounded to
a whole percent. A team with no deadline in the period reads `none due`.

- route: /reports
- requires:
  - [Signed-in agent](../../fixtures/portal-agent.md)
- params:
  - `from` — the first day, `YYYY-MM-DD`
  - `to` — the last day, `YYYY-MM-DD`
- code: `repo://gamma/apps/it-portal/src/routes/reports/+page.svelte` @d8fe0a7a8ed3
- code: `repo://gamma/apps/it-portal/src/routes/reports/+page.server.ts` @8d74ba59e213

## Components

### reports-heading

- role: heading
- name: Reports
- verify: visible(locator="#reports-heading")
- verify: title(equals="Reports")

### from-date

A date box labelled From. A date box has no ARIA role, so the book finds it by its id.

- selector: #from
- role: none
- name: none
- verify: value(locator="#from-date", matches="^\\d{4}-\\d{2}-\\d{2}$")
- keyboard: reachable by Tab
- verify: focusable(locator="#from-date")

### to-date

A date box labelled To.

- selector: #to
- role: none
- name: none
- verify: value(locator="#to-date", matches="^\\d{4}-\\d{2}-\\d{2}$")
- keyboard: reachable by Tab
- verify: focusable(locator="#to-date")

### run-reports

- role: button
- name: Run
- verify: visible(locator="#run-reports")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#run-reports")

### queue-section

Under it, `<n> tickets in the period.` and one card per grouping.

- role: heading
- name: Queue
- verify: visible(locator="#queue-section")

### by-status

- role: heading
- name: By status
- verify: visible(locator="#by-status")

### by-team

- role: heading
- name: By team
- verify: visible(locator="#by-team")

### workload-section

- role: heading
- name: Workload
- verify: visible(locator="#workload-section")

### sla-section

Under it, a table with the columns Team, First response, Resolution, Avg response and Avg
resolution. A period with no deadline says `No deadlines fell in the period.`

- role: heading
- name: SLA attainment
- verify: visible(locator="#sla-section")

### avg-resolution-column

- role: columnheader
- name: Avg resolution
- verify: visible(locator="#avg-resolution-column")

## Interactions

### run-for-a-period

- on: [run-reports](#run-reports)
- trigger: click
- role: button
- name: Run
- keyboard: Enter in either date box submits the form
- verify: focusable(locator="#run-reports", activates="Enter")
- when: both dates are written
  - arrange: fill(locator="#from-date", value="2026-01-01")
  - arrange: fill(locator="#to-date", value="2026-01-31")
- does: the period lands in the address
  - verify: url(equals="/reports?from=2026-01-01&to=2026-01-31")
- does: the reloaded page keeps the period in the date boxes
  - verify: value(locator="#from-date", equals="2026-01-01")
- code: `repo://gamma/apps/it-portal/src/routes/reports/+page.server.ts::load` @8d74ba59e213

### unreadable-date

- on: [from-date](#from-date)
- trigger: navigate
- role: none
- name: none
- keyboard: none, because the address is typed rather than a control operated
- when: the address carries a From the portal cannot read beside a readable To
  - arrange: visit(path="/reports?from=yesterday&to=2026-01-31")
- does: the unreadable From falls back to 30 days before today, a real date
  - verify: value(locator="#from-date", matches="^20\\d{2}-\\d{2}-\\d{2}$")
- does: the readable To beside it is kept
  - verify: value(locator="#to-date", equals="2026-01-31")
- code: `repo://gamma/apps/it-portal/src/routes/reports/+page.server.ts::load` @8d74ba59e213

## Screen states

### loaded

- fixture: portal-agent
- shows:
  - [reports-heading](#reports-heading)
  - [run-reports](#run-reports)
  - [queue-section](#queue-section)
  - [workload-section](#workload-section)
  - [sla-section](#sla-section)
