---
type: fixture
slug: sla-team-resolved
title: A fresh team's resolved ticket
---
# A fresh team's resolved ticket

This fixture makes up a team id no other ticket uses, so a call filtered on it counts only the
ticket made here. The seeded customer `casey` opens a `software`/`normal` ticket, which runs on the
seeded policy of 120 and 960 minutes. The seeded agent `alex` hands it to the made-up team, which
stops the response [timer](../concepts/sla-timer.md), then moves it to `in_progress` and resolves
it, which stops the resolution timer. Both timers stop within seconds of the start, so both meet
their targets.

- provides:
  - team — the made-up team id, such as `sla-book-done-1761470000000000000`
    - from: [team](#team)
    - read: team
  - id — the ticket's id
    - from: [open](#open)
    - read: id

## Steps

### team

- kind: seed
- run: printf '{"team":"sla-book-done-%s"}' "$(date +%s%N)"

### open

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d '{"title":"SLA book attainment ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_SOFTWARE","priority":"TICKET_PRIORITY_NORMAL"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && exit 0; sleep 1; done; exit 1

### hand-to-team

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"team_id\":\"$team\"}" localhost:50051 ticket.v1.TicketService/AssignTicket >/dev/null

### handed

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,os,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("teamId") == os.environ["team"] else 1)' && exit 0; sleep 1; done; exit 1

### start-work

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"to_status\":\"TICKET_STATUS_IN_PROGRESS\"}" localhost:50051 ticket.v1.TicketService/TransitionTicket >/dev/null

### resolve

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"to_status\":\"TICKET_STATUS_RESOLVED\"}" localhost:50051 ticket.v1.TicketService/TransitionTicket >/dev/null

### resolution-stopped

- kind: verify
- run: for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("resolution", {}).get("stopped") else 1)' && exit 0; sleep 1; done; exit 1
