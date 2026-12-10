---
type: screen
slug: admin-users
title: Users and roles
---
# Users and roles

The first of the admin pages: every account with its email, team and role, and a role picker
per account. Saving a picker answers `Role saved.` Every `/admin` page carries the admin tabs
and opens for an admin only, as the [access rule](../../concepts/access.md) says. An agent who
opens one meets the bare [Forbidden](forbidden.md) page that names their role.

Changing a role here moves a seeded account, which other people on this stack sign in as, so
this book checks the list and the refusal and leaves the role change to a run that can create
an account of its own.

- route: /admin
- requires:
  - [Signed-in admin](../../fixtures/portal-admin.md)
- params:
  - none
- detail: [Access](../../concepts/access.md)
- code: `repo://gamma/apps/it-portal/src/routes/admin/+page.svelte` @8a93de4c6691
- code: `repo://gamma/apps/it-portal/src/routes/admin/+page.server.ts` @d560005dbca4
- code: `repo://gamma/apps/it-portal/src/routes/admin/+layout.svelte` @be1241b2fd60
- code: `repo://gamma/apps/it-portal/src/routes/admin/+layout.server.ts` @b75bec396e69

## Components

### users-heading

- role: heading
- name: Users and roles
- verify: visible(locator="#users-heading")
- verify: title(equals="Users and roles")

### tab-users

The tab of the page the admin is on carries `aria-current="page"`.

- role: link
- name: Users and roles
- verify: attribute(locator="#tab-users", name="aria-current", equals="page")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-users", activates="Enter")
- leads-to: [Users and roles](admin-users.md)

### tab-teams

- role: link
- name: Teams
- verify: visible(locator="#tab-teams")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-teams")
- leads-to: [Teams](admin-teams.md)

### tab-sla

- role: link
- name: SLA policies
- verify: visible(locator="#tab-sla")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-sla")
- leads-to: [SLA policies](admin-sla.md)

### tab-reports

- role: link
- name: Scheduled reports
- verify: visible(locator="#tab-reports")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-reports")
- leads-to: [Scheduled reports](admin-reports.md)

### tab-audit

- role: link
- name: Audit log
- verify: visible(locator="#tab-audit")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-audit")
- leads-to: [Audit log](admin-audit.md)

### email-column

- role: columnheader
- name: Email
- verify: visible(locator="#email-column")

### role-column

- role: columnheader
- name: Role
- verify: visible(locator="#role-column")

### nav-admin

The header's Admin link, drawn for an admin only and marked current on every `/admin` page.
An agent's header lacks it, as the [queue](queue.md) checks.

- role: link
- name: Admin
- verify: attribute(locator="#nav-admin", name="aria-current", equals="page")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#nav-admin")
- leads-to: [Users and roles](admin-users.md)

## Interactions

### go-to-teams

- on: [tab-teams](#tab-teams)
- trigger: click
- role: link
- name: Teams
- keyboard: Enter on the focused link
- verify: focusable(locator="#tab-teams", activates="Enter")
- does: the Teams page opens with the Teams tab marked current
  - verify: attribute(locator="admin-teams.md#tab-teams", name="aria-current", equals="page")
- code: `repo://gamma/apps/it-portal/src/routes/admin/+layout.svelte` @be1241b2fd60

### go-to-sla

- on: [tab-sla](#tab-sla)
- trigger: click
- role: link
- name: SLA policies
- keyboard: Enter on the focused link
- verify: focusable(locator="#tab-sla", activates="Enter")
- does: the SLA policies page opens
  - verify: visible(locator="admin-sla.md#sla-heading")
- code: `repo://gamma/apps/it-portal/src/routes/admin/+layout.svelte` @be1241b2fd60

### go-to-scheduled-reports

- on: [tab-reports](#tab-reports)
- trigger: click
- role: link
- name: Scheduled reports
- keyboard: Enter on the focused link
- verify: focusable(locator="#tab-reports", activates="Enter")
- does: the Scheduled reports page opens
  - verify: visible(locator="admin-reports.md#schedules-heading")
- code: `repo://gamma/apps/it-portal/src/routes/admin/+layout.svelte` @be1241b2fd60

### go-to-audit

- on: [tab-audit](#tab-audit)
- trigger: click
- role: link
- name: Audit log
- keyboard: Enter on the focused link
- verify: focusable(locator="#tab-audit", activates="Enter")
- does: the Audit log page opens and asks for an object id
  - verify: visible(locator="admin-audit.md#audit-prompt", text="Enter a ticket, device or user id to read its chain of changes.")
- code: `repo://gamma/apps/it-portal/src/routes/admin/+layout.svelte` @be1241b2fd60

## Screen states

### loaded

- fixture: portal-admin
- shows:
  - [users-heading](#users-heading)
  - [tab-teams](#tab-teams)
  - [tab-sla](#tab-sla)
  - [tab-reports](#tab-reports)
  - [tab-audit](#tab-audit)
  - [email-column](#email-column)
  - [role-column](#role-column)

## Passages

### open-teams

- from: [loaded](#loaded)
- steps:
  - [go-to-teams](#go-to-teams)
- to: [loaded](admin-teams.md#loaded)
- requests:
  - GET /admin/teams/__data.json

### open-sla

- from: [loaded](#loaded)
- steps:
  - [go-to-sla](#go-to-sla)
- to: [loaded](admin-sla.md#loaded)
- requests:
  - GET /admin/sla/__data.json

### open-scheduled-reports

- from: [loaded](#loaded)
- steps:
  - [go-to-scheduled-reports](#go-to-scheduled-reports)
- to: [loaded](admin-reports.md#loaded)
- requests:
  - GET /admin/reports/__data.json

### open-audit

- from: [loaded](#loaded)
- steps:
  - [go-to-audit](#go-to-audit)
- to: [prompt](admin-audit.md#prompt)
- requests:
  - GET /admin/audit/__data.json
