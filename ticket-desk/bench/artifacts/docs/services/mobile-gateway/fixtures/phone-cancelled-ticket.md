---
type: fixture
slug: phone-cancelled-ticket
title: Cancelled phone ticket
---
# Cancelled phone ticket

A ticket Casey opened from the phone, which the desk then cancelled as a duplicate. The phone has
no route for an agent's work, so the second step cancels the ticket the way an agent's app does, by
calling the ticket service with the desk's service token.

- lifetime: scenario
- provides:
  - cancelled_ticket_id — the id of the cancelled ticket
    - from: [open-ticket](#open-ticket)
    - read: cancelled_ticket_id

## Steps

### open-ticket

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"title":"Badge reader rejects my card","description":"Opened by the book to be cancelled.","category":"access","priority":"low"}' http://127.0.0.1:47080/v1/tickets | python3 -c 'import json,sys; print(json.dumps({"cancelled_ticket_id": json.load(sys.stdin)["ticket"]["id"]}))'

### cancel

- kind: seed
- run: "$HOME/.cache/zeta-mobile-gateway-book/bin/grpcurl" -plaintext -H 'authorization: Bearer mobile-gateway-book-service-token' -d "{\"ticket_id\":\"$cancelled_ticket_id\",\"reason\":\"duplicate\"}" 127.0.0.1:47051 ticket.v1.TicketService/CancelTicket >&2
