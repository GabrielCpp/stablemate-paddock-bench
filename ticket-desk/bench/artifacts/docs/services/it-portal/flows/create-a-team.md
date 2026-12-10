---
type: flow
slug: create-a-team
title: Try to create a team without a name
---
# Try to create a team without a name

An admin opens the Teams page from the admin tabs and presses Create team before naming the
team. The portal refuses, and nothing is created.

- fixture: portal-admin
- start: an admin may open Teams and its new-team card
- verify: visible(locator="../gui/screens/admin-teams.md#new-team-heading")
- steps:
  - [Users and roles loaded](../gui/screens/admin-users.md#loaded)
  - [Open Teams](../gui/screens/admin-users.md#open-teams)
  - [Create team](../gui/screens/admin-teams.md#create-unnamed-team)
  - [Teams loaded](../gui/screens/admin-teams.md#loaded)
- end: the page names what is missing
- verify: visible(locator="../gui/screens/admin-teams.md#form-error", text="Name the team.")
