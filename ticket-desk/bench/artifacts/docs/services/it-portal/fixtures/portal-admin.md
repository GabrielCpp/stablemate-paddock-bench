---
type: fixture
slug: portal-admin
title: Signed-in admin
---
# Signed-in admin

Signs the browser in to the portal as the seeded administrator `admin@example.com` through the
local identity provider, the same way [the agent sign-in](portal-agent.md) does. The admin's
header carries the Admin link and the `/admin` pages open. Each scenario signs in for itself,
for the reason the agent sign-in gives.

- lifetime: scenario

## Steps

### sign-in

- kind: seed
- open: [Queue](../gui/screens/queue.md)
- arrange: click("text=admin@example.com")
