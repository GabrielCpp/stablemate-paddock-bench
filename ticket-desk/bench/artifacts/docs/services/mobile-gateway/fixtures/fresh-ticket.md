---
type: fixture
slug: fresh-ticket
title: Fresh ticket
---
# Fresh ticket

A new ticket Casey opened from the phone a moment ago. It is open, nobody is assigned and nobody
has replied, so a claim can reply to it without touching a seeded ticket.

- lifetime: scenario
- provides:
  - ticket_id — the id of the new ticket
    - from: [open-ticket](#open-ticket)
    - read: ticket_id

## Steps

### open-ticket

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"title":"Mouse wheel skips","description":"Opened by the book.","category":"hardware","priority":"low"}' http://127.0.0.1:47080/v1/tickets | python3 -c 'import json,sys; print(json.dumps({"ticket_id": json.load(sys.stdin)["ticket"]["id"]}))'
