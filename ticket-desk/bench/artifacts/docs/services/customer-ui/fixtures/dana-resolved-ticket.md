---
type: fixture
slug: dana-resolved-ticket
title: Dana's resolved ticket
---
# Dana's resolved ticket

Dana owns a new ticket that the agent Alex took, started and resolved. The script opens the
ticket through the ticket service as Dana, then assigns it to Alex and moves it to `in_progress`
and then `resolved` as Alex, the way the agent portal does. One such ticket is made per run and
shared by every claim that only reads it. A claim that reopens a ticket uses
[a ticket to reopen](dana-ticket-to-reopen.md) instead.

- provides:
  - id — the ticket's id, such as `TD-15`
    - from: [resolve](#resolve)
    - read: id
  - title — the ticket's title, unique to this run
    - from: [resolve](#resolve)
    - read: title
- lifetime: lap
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### resolve

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py resolved dana@example.com "Laptop fan is loud"
