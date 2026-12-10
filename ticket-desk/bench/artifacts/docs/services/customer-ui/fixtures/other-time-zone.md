---
type: fixture
slug: other-time-zone
title: Other time zone
---
# Other time zone

Dana is signed in, and a time zone that differs from the one Dana's preferences hold is ready to
type: `Europe/Lisbon`, or `Europe/Berlin` when Dana's time zone already is `Europe/Lisbon`. A
save that stores nothing therefore leaves a different value on the settings page.

- provides:
  - zone — an IANA time zone Dana's preferences do not hold yet
    - from: [pick](#pick)
    - read: zone
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### pick

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py zone dana@example.com
