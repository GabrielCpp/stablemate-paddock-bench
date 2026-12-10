---
type: fixture
slug: dana-ticket-to-answer
title: Dana's ticket to answer
---
# Dana's ticket to answer

Dana is signed in and owns a new open ticket on which the agent Alex left one public reply, made
for this scenario alone, because the scenario replies to it.

- provides:
  - id — the ticket's id
    - from: [reply](#reply)
    - read: id
  - title — the ticket's title, unique to this scenario
    - from: [reply](#reply)
    - read: title
  - reply — the text of Alex's reply
    - from: [reply](#reply)
    - read: reply
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### reply

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py replied dana@example.com "Docking station beeps"
