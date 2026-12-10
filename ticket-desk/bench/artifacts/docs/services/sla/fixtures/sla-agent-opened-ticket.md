---
type: fixture
slug: sla-agent-opened-ticket
title: Ticket an agent opened for a customer
---
# Ticket an agent opened for a customer

This fixture has the seeded agent `alex` open a new `hardware`/`high` ticket on behalf of the
seeded customer `casey`, then waits until the `sla-clock` process has started its
[timers](../concepts/sla-timer.md). No policy is stored for `hardware`/`high`, so the ticket gets
the seeded `access`/`high` policy of 30 and 240 minutes. Nobody assigns the ticket, so it has no
team.

- provides:
  - id — the ticket's id
    - from: [open](#open)
    - read: id

## Steps

### open

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d '{"title":"SLA book agent-opened ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_HARDWARE","priority":"TICKET_PRIORITY_HIGH","on_behalf_of":"casey"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && exit 0; sleep 1; done; exit 1
