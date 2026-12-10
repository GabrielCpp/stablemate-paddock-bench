---
type: fixture
slug: portal-agent
title: Signed-in agent
---
# Signed-in agent

Signs the browser in to the portal as Alex, the seeded agent `alex@example.com`, through the
local identity provider. Opening the queue without a session redirects to `/auth/login`, which
sends the browser to the provider. Picking the account returns it to `/auth/callback`, which
stores the session in the `it-portal_sid` cookie and lands on the queue.

Each scenario signs in for itself. A scenario that signs out ends its session on the portal's
server, and a session whose token cannot be refreshed ends too, so one session shared across a
run would leave every later scenario on the sign-in page.

- lifetime: scenario

## Steps

### sign-in

- kind: seed
- open: [Queue](../gui/screens/queue.md)
- arrange: click("text=alex@example.com")
