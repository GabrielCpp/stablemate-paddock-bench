---
type: fixture
slug: phone-resolved-ticket
title: Resolved phone ticket
---
# Resolved phone ticket

A ticket Casey opened from the phone, which the desk then worked and marked resolved a moment ago.
The phone has no route for an agent's work, so the second step moves the ticket the way an agent's
app does, by calling the ticket service with the desk's service token.

- lifetime: scenario
- provides:
  - ticket_id — the id of the resolved ticket
    - from: [open-ticket](#open-ticket)
    - read: ticket_id

## Steps

### open-ticket

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"title":"Headset crackles on calls","description":"Opened by the book to be resolved.","category":"hardware","priority":"low"}' http://127.0.0.1:47080/v1/tickets | python3 -c 'import json,sys; print(json.dumps({"ticket_id": json.load(sys.stdin)["ticket"]["id"]}))'

### resolve

- kind: seed
- run: for s in TICKET_STATUS_IN_PROGRESS TICKET_STATUS_RESOLVED; do "$HOME/.cache/zeta-mobile-gateway-book/bin/grpcurl" -plaintext -H 'authorization: Bearer mobile-gateway-book-service-token' -d "{\"ticket_id\":\"$ticket_id\",\"to_status\":\"$s\"}" 127.0.0.1:47051 ticket.v1.TicketService/TransitionTicket >&2 || exit 1; done

### confirm

- kind: verify
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" "http://127.0.0.1:47080/v1/tickets/$ticket_id" | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin)["ticket"]["status"] == "resolved" else 1)'
