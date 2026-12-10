---
type: fixture
slug: replied-ticket
title: Replied ticket
---
# Replied ticket

Dana owns a new open ticket on which the agent Alex left one public reply. One such ticket is
made per run and every claim that only reads it shares it, so the runs do not bury Dana's seeded
tickets under new ones. A claim that replies to a ticket uses
[a ticket to answer](dana-ticket-to-answer.md) instead.

- provides:
  - id — the ticket's id
    - from: [reply](#reply)
    - read: id
  - title — the ticket's title, unique to this run
    - from: [reply](#reply)
    - read: title
  - reply — the text of Alex's reply
    - from: [reply](#reply)
    - read: reply
- lifetime: lap
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### reply

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py replied dana@example.com "Headset crackles"
