---
type: fixture
slug: dana-newest-ticket
title: Dana's newest ticket
---
# Dana's newest ticket

Dana is signed in and has just opened a ticket through the ticket service, so it is the newest of
Dana's tickets and the first card on Home. It carries a fresh title, the description "Opened by
the book fixture.", the Software category and Normal priority, and has no comment, no file and no
assignee.

- provides:
  - id — the ticket's id
    - from: [open](#open)
    - read: id
  - title — the ticket's title, unique to this scenario
    - from: [open](#open)
    - read: title
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### open

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py plain dana@example.com "Mouse double-clicks"
