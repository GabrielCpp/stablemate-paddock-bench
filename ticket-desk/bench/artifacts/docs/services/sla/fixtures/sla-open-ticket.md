---
type: fixture
slug: sla-open-ticket
title: Open customer ticket
---
# Open customer ticket

This fixture opens a new ticket as the seeded customer `casey` through the ticket service, then
waits until the `sla-clock` process has started its two [timers](../concepts/sla-timer.md). The
caller passes the category and the priority as the ticket service's enum suffixes, such as
`ACCESS` and `NORMAL`. A customer may open only `LOW` and `NORMAL` tickets. Nobody acts on the
ticket afterwards, so both timers keep running.

- args: category priority
- provides:
  - id — the new ticket's id, such as `TD-15`
    - from: [open](#open)
    - read: id

## Steps

### open

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d "{\"title\":\"SLA book $category $priority ticket\",\"description\":\"Opened by the sla book.\",\"category\":\"TICKET_CATEGORY_$category\",\"priority\":\"TICKET_PRIORITY_$priority\"}" localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && exit 0; sleep 1; done; exit 1
