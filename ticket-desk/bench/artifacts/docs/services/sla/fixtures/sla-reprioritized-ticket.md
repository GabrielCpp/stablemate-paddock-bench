---
type: fixture
slug: sla-reprioritized-ticket
title: Reprioritized ticket
---
# Reprioritized ticket

This fixture opens a new `other`/`low` ticket as the seeded customer `casey`, so both
[timers](../concepts/sla-timer.md) start on the seeded `other`/`low` policy of 480 and 2400
minutes. The seeded agent `alex` then raises its priority to `normal`. The last step waits until
the resolution timer carries the `normal` target of 960 minutes.

- provides:
  - id — the ticket's id
    - from: [open](#open)
    - read: id

## Steps

### open

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d '{"title":"SLA book reprioritized ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_OTHER","priority":"TICKET_PRIORITY_LOW"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && exit 0; sleep 1; done; exit 1

### raise-priority

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"priority\":\"TICKET_PRIORITY_NORMAL\",\"update_mask\":{\"paths\":[\"priority\"]}}" localhost:50051 ticket.v1.TicketService/UpdateTicket >/dev/null

### retargeted

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("resolution", {}).get("targetMinutes") == 960 else 1)' && exit 0; sleep 1; done; exit 1
