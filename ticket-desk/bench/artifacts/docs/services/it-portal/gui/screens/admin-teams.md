---
type: screen
slug: admin-teams
title: Teams
---
# Teams

Every team as an editable card: its name, its lead and its members, picked from the staff,
which is every account that is not a customer. A card's Save team renames the team, sets its
lead and replaces its member list with the ticked boxes. The last card creates a new team and
answers `Team created.`, and a saved card answers `Team saved.`

Every card's name box is named `Team name` and every lead list `Team lead`, the new team's
included, so a screen reader cannot tell one card's controls from another's. The book can
neither type into the new team's box nor read one team's name back without that distinction,
so creating and renaming a team stay unchecked until each card's controls carry the team's
name.

- route: /admin/teams
- requires:
  - [Signed-in admin](../../fixtures/portal-admin.md)
- params:
  - none
- code: `repo://gamma/apps/it-portal/src/routes/admin/teams/+page.svelte` @69f750fde2f1
- code: `repo://gamma/apps/it-portal/src/routes/admin/teams/+page.server.ts` @fac1e8a53091

## Components

### teams-heading

- role: heading
- name: Teams
- verify: visible(locator="#teams-heading")
- verify: title(equals="Teams")

### tab-teams

The admin tab of this page, marked as the current page.

- role: link
- name: Teams
- verify: attribute(locator="#tab-teams", name="aria-current", equals="page")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#tab-teams")

### new-team-heading

- role: heading
- name: New team
- verify: visible(locator="#new-team-heading")

### create-team

- role: button
- name: Create team
- verify: visible(locator="#create-team")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#create-team", activates="Enter")

### form-error

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until a form action refuses
  - fixture: portal-admin
  - verify: hidden(locator="#form-error")

## Interactions

### create-unnamed-team

- on: [create-team](#create-team)
- trigger: click
- role: button
- name: Create team
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#create-team", activates="Enter")
- when: the new team's name box is left empty
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="Name the team.")
- code: `repo://gamma/apps/it-portal/src/routes/admin/teams/+page.server.ts::actions` @fac1e8a53091

## Screen states

### loaded

- fixture: portal-admin
- shows:
  - [teams-heading](#teams-heading)
  - [new-team-heading](#new-team-heading)
  - [create-team](#create-team)
