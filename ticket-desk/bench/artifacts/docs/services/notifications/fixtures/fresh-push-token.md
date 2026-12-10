---
type: fixture
slug: fresh-push-token
title: Fresh push token
---
# Fresh push token

The fixture makes up a push token no earlier run used, from the clock in nanoseconds. It writes
nothing, so a RegisterDevice claim that sends the token creates a device and never replaces one
somebody else registered.

- provides:
  - value — a push token of the form `qa-device-<nanoseconds>`
    - from: [mint](#mint)

## Steps

### mint

- kind: run
- run: python3 docs/services/notifications/ops/qa_notify.py fresh --prefix qa-device
