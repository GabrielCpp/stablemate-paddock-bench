---
type: fixture
slug: one-unread-notification
title: One unread notification
---
# One unread notification

Dana is signed in and has exactly one unread notification, sent for this scenario. The script
first marks Dana's earlier notifications read, all of which earlier scenarios sent, then sends a
new one through the notifications service and waits until Dana's unread count is one.

- provides:
  - title — the notification's title, unique to this scenario
    - from: [notify](#notify)
    - read: title
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### notify

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py notify dana@example.com "Your ticket has a new reply"
