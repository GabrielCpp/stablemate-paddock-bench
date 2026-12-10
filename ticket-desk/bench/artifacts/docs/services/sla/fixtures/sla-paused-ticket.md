---
type: fixture
slug: sla-paused-ticket
title: Ticket waiting on the customer
---
# Ticket waiting on the customer

This fixture opens a new `software`/`normal` ticket as the seeded customer `casey`. The seeded
agent `alex` then assigns it to himself, which moves it to `triaged` in the `workplace` team, and
moves it to `pending_customer`. Each step waits until the [timers](../concepts/sla-timer.md) show
its effect before the next one runs, because the `sla-clock` process may read two quick changes
in either order.

- provides:
  - id — the ticket's id
    - from: [open](#open)
    - read: id

## Steps

### open

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d '{"title":"SLA book paused ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_SOFTWARE","priority":"TICKET_PRIORITY_NORMAL"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && exit 0; sleep 1; done; exit 1

### assign

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"assignee_id\":\"alex\"}" localhost:50051 ticket.v1.TicketService/AssignTicket >/dev/null

### assigned

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("teamId") == "workplace" else 1)' && exit 0; sleep 1; done; exit 1

### wait-on-customer

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"to_status\":\"TICKET_STATUS_PENDING_CUSTOMER\"}" localhost:50051 ticket.v1.TicketService/TransitionTicket >/dev/null

### paused

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("paused") else 1)' && exit 0; sleep 1; done; exit 1
