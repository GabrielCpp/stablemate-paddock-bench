---
type: fixture
slug: sla-reopened-ticket
title: Reopened ticket
---
# Reopened ticket

This fixture opens a new `hardware`/`normal` ticket as the seeded customer `casey`. The seeded
agent `alex` assigns it to himself, moves it to `in_progress` and resolves it. Once the
resolution [timer](../concepts/sla-timer.md) has stopped, `casey` reopens the ticket, which moves
it back to `open`. The last step waits until the resolution timer runs again.

- provides:
  - id — the ticket's id
    - from: [open](#open)
    - read: id

## Steps

### open

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d '{"title":"SLA book reopened ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_HARDWARE","priority":"TICKET_PRIORITY_NORMAL"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && exit 0; sleep 1; done; exit 1

### assign

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"assignee_id\":\"alex\"}" localhost:50051 ticket.v1.TicketService/AssignTicket >/dev/null

### assigned

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("teamId") == "workplace" else 1)' && exit 0; sleep 1; done; exit 1

### start-work

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"to_status\":\"TICKET_STATUS_IN_PROGRESS\"}" localhost:50051 ticket.v1.TicketService/TransitionTicket >/dev/null

### resolve

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"to_status\":\"TICKET_STATUS_RESOLVED\"}" localhost:50051 ticket.v1.TicketService/TransitionTicket >/dev/null

### resolution-stopped

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("resolution", {}).get("stopped") else 1)' && exit 0; sleep 1; done; exit 1

### reopen

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d "{\"ticket_id\":\"$id\"}" localhost:50051 ticket.v1.TicketService/ReopenTicket >/dev/null

### resolution-running

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("resolution", {}).get("running") else 1)' && exit 0; sleep 1; done; exit 1
