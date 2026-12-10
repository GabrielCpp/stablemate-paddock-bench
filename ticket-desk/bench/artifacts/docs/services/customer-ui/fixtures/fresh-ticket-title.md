---
type: fixture
slug: fresh-ticket-title
title: Fresh ticket title
---
# Fresh ticket title

Dana is signed in, and a ticket title no ticket carries yet is ready to type, so the ticket a
scenario opens is the only one with that title.

- provides:
  - title — a ticket title unique to this scenario
    - from: [make-title](#make-title)
    - read: title
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario

## Steps

### make-title

- kind: seed
- run: printf '{"title":"Printer jams on page two %s"}' "$(date +%s%N)"
