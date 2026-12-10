---
type: flow
slug: review-admin-settings
title: Review the SLA policies and the audit log
---
# Review the SLA policies and the audit log

An admin reads the SLA targets, then looks an object up in the audit log. The walk changes
nothing.

- fixture: portal-admin
- start: an admin may open the audit log
- verify: visible(locator="../gui/screens/admin-audit.md#audit-heading")
- steps:
  - [Users and roles loaded](../gui/screens/admin-users.md#loaded)
  - [Open SLA policies](../gui/screens/admin-users.md#open-sla)
  - [Open the audit log](../gui/screens/admin-sla.md#go-to-audit)
  - [Audit log shown](../gui/screens/admin-audit.md#prompt)
  - [Show an unknown object](../gui/screens/admin-audit.md#show-unknown-object)
  - [Audit log shown](../gui/screens/admin-audit.md#prompt)
- end: the audit log says the object has no events
- verify: visible(locator="../gui/screens/admin-audit.md#audit-events", text="No events for that object.")
