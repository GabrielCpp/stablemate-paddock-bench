---
type: screen
slug: admin-sla
title: SLA policies
---
# SLA policies

The deadlines every new ticket gets, one policy per category and priority: minutes to the first
response, minutes to resolution, and what happens on a breach. The [SLA timers](../../concepts/sla-timers.md)
of each ticket run against these targets. The form below the table adds a policy for a pair
that has none, or replaces the pair's policy, and answers `Policy saved.` Both targets are whole
minutes of at least 1. Remove deletes the pair's policy and answers `Policy removed.`

Every category and priority pair is one shared record, and the seed may already hold any of
them. A save or a remove would change what every other run on this stack measures, so this book
checks the table and the form and leaves those two acts unchecked.

- route: /admin/sla
- requires:
  - [Signed-in admin](../../fixtures/portal-admin.md)
- params:
  - none
- detail: [SLA timers](../../concepts/sla-timers.md)
- code: `repo://gamma/apps/it-portal/src/routes/admin/sla/+page.svelte` @011e27a810df
- code: `repo://gamma/apps/it-portal/src/routes/admin/sla/+page.server.ts` @bbd409bce348

## Components

### sla-heading

- role: heading
- name: SLA policies
- verify: visible(locator="#sla-heading")
- verify: title(equals="SLA policies")

### escalation-column

- role: columnheader
- name: Escalation
- verify: visible(locator="#escalation-column")

### policy-form-heading

- role: heading
- name: Add or change a policy
- verify: visible(locator="#policy-form-heading")

### policy-category

The five categories, `hardware` first.

- role: combobox
- name: Category
- verify: value(locator="#policy-category", equals="hardware")

### policy-priority

`low`, `normal`, `high` and `critical`, `low` first.

- role: combobox
- name: Priority
- verify: value(locator="#policy-priority", equals="low")

### first-response-minutes

- role: spinbutton
- name: First response (minutes)
- verify: attribute(locator="#first-response-minutes", name="min", equals="1")

### resolution-minutes

- role: spinbutton
- name: Resolution (minutes)
- verify: attribute(locator="#resolution-minutes", name="min", equals="1")

### notify-lead

- role: checkbox
- name: Tell the team lead on a breach
- verify: visible(locator="#notify-lead")

### raise-priority

- role: checkbox
- name: Raise the priority on a breach
- verify: visible(locator="#raise-priority")

### save-policy

- role: button
- name: Save policy
- verify: visible(locator="#save-policy")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#save-policy")

### tab-audit

The admin tab every `/admin` page carries.

- role: link
- name: Audit log
- verify: visible(locator="#tab-audit")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-audit")
- leads-to: [Audit log](admin-audit.md)

## Interactions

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
  - [sla-heading](#sla-heading)
  - [escalation-column](#escalation-column)
  - [policy-form-heading](#policy-form-heading)
  - [save-policy](#save-policy)
