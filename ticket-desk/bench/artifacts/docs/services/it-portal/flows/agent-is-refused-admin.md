---
type: flow
slug: agent-is-refused-admin
title: An agent is refused the admin pages
---
# An agent is refused the admin pages

An agent types an admin address and is turned away with the reason. The walk changes nothing.

- fixture: portal-agent
- start: an agent is signed in and may reach an admin address by typing it
- verify: visible(locator="../gui/screens/forbidden.md#forbidden-heading")
- steps:
  - [Open /admin](../gui/screens/forbidden.md#agent-opens-admin)
  - [Refused](../gui/screens/forbidden.md#refused)
- end: the page names the agent's role as the reason
- verify: visible(locator="../gui/screens/forbidden.md#forbidden-reason", text="Your role (agent) cannot open this page.", count=1)
