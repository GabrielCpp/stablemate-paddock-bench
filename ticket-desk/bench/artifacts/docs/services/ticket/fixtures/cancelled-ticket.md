---
type: fixture
slug: cancelled-ticket
title: Cancelled ticket of Casey
---
# Cancelled ticket of Casey

The seeded customer `casey` opens a fresh ticket, and the seeded agent `alex` cancels it through `CancelTicket`. A cancelled ticket is terminal: it takes no assignment, no comment and no further move.

- provides:
  - id — the new ticket's id
    - from: [create](#create)
    - read: id
- lifetime: scenario

## Steps

### create

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/casey)" -d '{"title":"QA fixture ticket cancelled","category":"TICKET_CATEGORY_OTHER"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### cancel

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50051 ticket.v1.TicketService/CancelTicket >&2
