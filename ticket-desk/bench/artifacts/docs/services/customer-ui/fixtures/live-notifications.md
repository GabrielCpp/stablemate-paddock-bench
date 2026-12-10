---
type: fixture
slug: live-notifications
title: Live notifications
---
# Live notifications

Dana is signed in, and new notifications keep reaching Dana while the scenario runs. A process
sends one titled "Live update" and a unique suffix every two seconds until the scenario ends, so
an open page receives them over its notification stream.

- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### send

- kind: serve
- run: exec python3 -I docs/services/customer-ui/ops/zeta.py stream dana@example.com "Live update"
