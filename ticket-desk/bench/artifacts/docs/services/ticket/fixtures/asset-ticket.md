---
type: fixture
slug: asset-ticket
title: Ticket with Casey's laptop linked
---
# Ticket with Casey's laptop linked

The seeded customer `casey` opens a fresh hardware ticket, and the seeded agent `alex` links the seeded device `AS-1`, Casey's laptop `LT-1001`, through `LinkAsset`. The ticket's device list holds `AS-1` alone.

- provides:
  - id — the new ticket's id
    - from: [create](#create)
    - read: id
- lifetime: scenario

## Steps

### create

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/casey)" -d '{"title":"QA fixture ticket with device","category":"TICKET_CATEGORY_HARDWARE"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### link

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"asset_id\":\"AS-1\"}" localhost:50051 ticket.v1.TicketService/LinkAsset >&2
