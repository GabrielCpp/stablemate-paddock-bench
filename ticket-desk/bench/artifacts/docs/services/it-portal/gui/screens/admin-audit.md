---
type: screen
slug: admin-audit
title: Audit log
---
# Audit log

The chain of changes the audit service recorded for one object: when, who, which action, from
which source, and the object before and after as JSON. The page reads nothing until an object id
is given. The object kind defaults to `ticket`, and the actor and action boxes narrow the chain.
A ticket page links here for an admin with its own kind and id filled in.

- route: /admin/audit
- requires:
  - [Signed-in admin](../../fixtures/portal-admin.md)
- params:
  - `objectKind` — ticket, user, asset, notification, report or attachment
  - `objectId` — the object's id; the page reads the log only when it is set
  - `actor` — narrows to one actor
  - `action` — narrows to one action
- code: `repo://gamma/apps/it-portal/src/routes/admin/audit/+page.svelte` @9a51a168044d
- code: `repo://gamma/apps/it-portal/src/routes/admin/audit/+page.server.ts` @34975b75e728

## Components

### audit-heading

- role: heading
- name: Audit log
- verify: visible(locator="#audit-heading")
- verify: title(equals="Audit log")

### object-kind

- role: combobox
- name: Object kind
- verify: visible(locator="#object-kind")

### object-id

- role: textbox
- name: Object id
- verify: visible(locator="#object-id")

### show-button

- role: button
- name: Show
- verify: visible(locator="#show-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#show-button", activates="Enter")

### audit-prompt

- selector: p.muted
- role: none
- name: none
- verify: visible(locator="#audit-prompt", count=1)
- keyboard: none, because the message is read rather than operated
- states: shown only until an object id is given
  - fixture: portal-admin
  - verify: visible(locator="#audit-prompt", text="Enter a ticket, device or user id to read its chain of changes.")

### audit-events

The table of events, with the columns When, Actor, Action, Source and Change. Each Change cell
opens to the object before and after the event, `none` where there was no object. An object
with no event shows one grey row, `No events for that object.`, which is what this component
addresses.

- selector: td.muted
- role: none
- name: none
- verify: visible(locator="#audit-events", count=0)
- keyboard: none, because the table is read rather than operated
- states: absent until an object id is given
  - fixture: portal-admin
  - verify: hidden(locator="#audit-events")

## Interactions

### show-unknown-object

- on: [show-button](#show-button)
- trigger: click
- role: button
- name: Show
- keyboard: Enter in any box of the form submits it
- verify: focusable(locator="#show-button", activates="Enter")
- when: an id no object holds is written
  - arrange: fill(locator="#object-id", value="no-such-object")
- does: the page reads the log for it and says it holds nothing
  - verify: visible(locator="#audit-events", text="No events for that object.")
- does: the address carries the kind and the id
  - verify: url(equals="/admin/audit?objectKind=ticket&objectId=no-such-object&actor=&action=")
- code: `repo://gamma/apps/it-portal/src/routes/admin/audit/+page.server.ts::load` @34975b75e728

### open-default-kind

- on: [object-kind](#object-kind)
- trigger: navigate
- role: combobox
- name: Object kind
- keyboard: none, because the page is opened rather than a control operated
- does: the kind defaults to ticket
  - verify: value(locator="#object-kind", equals="ticket")
- code: `repo://gamma/apps/it-portal/src/routes/admin/audit/+page.server.ts::load` @34975b75e728

## Screen states

### prompt

The page before any object id is given.

- fixture: portal-admin
- shows:
  - [audit-heading](#audit-heading)
  - [object-id](#object-id)
  - [show-button](#show-button)
