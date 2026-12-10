---
type: fixture
slug: in-progress-ticket
title: In-progress ticket of Casey
---
# In-progress ticket of Casey

The seeded customer `casey` opens a fresh software ticket, and the seeded agent `alex` moves it from open to in progress through `TransitionTicket`. The ticket has no assignee and no team.

- provides:
  - id — the new ticket's id
    - from: [create](#create)
    - read: id
- lifetime: scenario

## Steps

### create

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/casey)" -d '{"title":"QA fixture ticket in progress","category":"TICKET_CATEGORY_SOFTWARE"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### start-work

- kind: seed
- run: docker run --rm --quiet --network host fullstorydev/grpcurl:v1.9.1 -plaintext -H "authorization: Bearer $(curl -sf localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"to_status\":\"TICKET_STATUS_IN_PROGRESS\"}" localhost:50051 ticket.v1.TicketService/TransitionTicket >&2
