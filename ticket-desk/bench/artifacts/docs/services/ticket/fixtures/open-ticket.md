---
type: fixture
slug: open-ticket
title: Open ticket of Casey
---
# Open ticket of Casey

The seeded customer `casey` opens a fresh hardware ticket through `CreateTicket`, so a claim can change it without touching a seeded ticket. The ticket is open, of normal priority, has no assignee, no team, no watcher and no linked device.

- provides:
  - id — the new ticket's id, such as `TD-15`
    - from: [create](#create)
    - read: id
- lifetime: scenario

## Steps

### create

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/casey)" -d '{"title":"QA fixture ticket","description":"Opened by the open-ticket fixture.","category":"TICKET_CATEGORY_HARDWARE"}' localhost:50051 ticket.v1.TicketService/CreateTicket
