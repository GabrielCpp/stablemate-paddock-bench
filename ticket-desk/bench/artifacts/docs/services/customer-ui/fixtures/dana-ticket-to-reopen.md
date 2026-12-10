---
type: fixture
slug: dana-ticket-to-reopen
title: Dana's ticket to reopen
---
# Dana's ticket to reopen

Dana is signed in and owns a new ticket that the agent Alex took, started and resolved, made for
this scenario alone, because the scenario reopens it.

- provides:
  - id — the ticket's id
    - from: [resolve](#resolve)
    - read: id
  - title — the ticket's title, unique to this scenario
    - from: [resolve](#resolve)
    - read: title
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### resolve

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py resolved dana@example.com "Keyboard keys stick"
