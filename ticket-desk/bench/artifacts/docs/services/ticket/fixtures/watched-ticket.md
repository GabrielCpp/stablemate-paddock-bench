---
type: fixture
slug: watched-ticket
title: Ticket Casey watches
---
# Ticket Casey watches

The seeded customer `casey` opens a fresh ticket and adds herself as its watcher through `AddWatcher`, so the ticket's watcher list holds `casey` alone.

- provides:
  - id — the new ticket's id
    - from: [create](#create)
    - read: id
- lifetime: scenario

## Steps

### create

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/casey)" -d '{"title":"QA fixture ticket watched","category":"TICKET_CATEGORY_NETWORK"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### watch

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/casey)" -d "{\"ticket_id\":\"$id\"}" localhost:50051 ticket.v1.TicketService/AddWatcher >&2
