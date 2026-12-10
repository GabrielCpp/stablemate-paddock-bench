---
type: screen
slug: forbidden
title: Forbidden
---
# Forbidden

What an agent meets at an admin address. The portal answers any path that starts with `/admin`
with status 403 for a role other than admin, before any page loads: a bare page titled
`Ticket Desk` with the heading `Forbidden`, the line `Your role (<role>) cannot open this page.`
and a Back link to `/`. It carries no header and no navigation. The rule is the
[access rule](../../concepts/access.md). Every page under `/admin` answers the same, and so
does `/administer`, because the rule matches the path prefix; this screen is the one at `/admin`. The same address opens
[Users and roles](admin-users.md) for an admin.

- route: /admin
- requires:
  - [Signed-in agent](../../fixtures/portal-agent.md)
- params:
  - none
- entry: /admin
- detail: [Access](../../concepts/access.md)
- code: `repo://gamma/apps/it-portal/src/hooks.server.ts` @f98e7663abc1

## Components

### forbidden-heading

- role: heading
- name: Forbidden
- verify: visible(locator="#forbidden-heading")
- verify: title(equals="Ticket Desk")

### forbidden-reason

`Your role (<role>) cannot open this page.`

- selector: p
- role: none
- name: none
- verify: visible(locator="#forbidden-reason", text="Your role (agent) cannot open this page.", count=1)

### back-link

- role: link
- name: Back
- verify: attribute(locator="#back-link", name="href", equals="/")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#back-link")
- leads-to: [Queue](queue.md)

## Interactions

### agent-opens-admin

- on: [forbidden-heading](#forbidden-heading)
- trigger: navigate
- role: heading
- name: Forbidden
- keyboard: none, because the address is typed rather than a control operated
- when: an agent opens `/admin`
  - arrange: visit(path="/admin")
- does: the agent is refused with a page naming their role
  - verify: visible(locator="#forbidden-reason", text="Your role (agent) cannot open this page.", count=1)
- does: the refused page offers only the way back
  - verify: visible(locator="#back-link")
- code: `repo://gamma/apps/it-portal/src/hooks.server.ts::handle` @f98e7663abc1

## Screen states

### refused

- fixture: portal-agent
- shows:
  - [forbidden-heading](#forbidden-heading)
  - [back-link](#back-link)
