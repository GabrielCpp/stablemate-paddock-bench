---
type: fixture
slug: sla-team-at-risk
title: Two tickets of a fresh team
---
# Two tickets of a fresh team

This fixture makes up a team id no other ticket uses, so a call filtered on it sees only the
tickets made here. The seeded customer `casey` opens an `access`/`normal` ticket and an
`access`/`low` ticket. Neither pair has a policy of its own, so the `normal` ticket gets the
seeded `hardware`/`normal` policy of 120 and 960 minutes, and the `low` ticket gets the seeded
`other`/`low` policy of 480 and 2400 minutes. The seeded agent `alex` then hands both tickets to
the made-up team. That change is an agent's, so it stops both response
[timers](../concepts/sla-timer.md), and each ticket keeps one running resolution timer.

- provides:
  - team — the made-up team id, such as `sla-book-risk-1761470000000000000`
    - from: [team](#team)
    - read: team
  - normal_id — the id of the `normal` ticket, whose resolution is due after 960 business minutes
    - from: [open-normal](#open-normal)
    - read: id
  - low_id — the id of the `low` ticket, whose resolution is due after 2400 business minutes
    - from: [open-low](#open-low)
    - read: id

## Steps

### team

- kind: seed
- run: printf '{"team":"sla-book-risk-%s"}' "$(date +%s%N)"

### open-normal

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d '{"title":"SLA book at-risk normal ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_ACCESS","priority":"TICKET_PRIORITY_NORMAL"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### open-low

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/casey)" -d '{"title":"SLA book at-risk low ticket","description":"Opened by the sla book.","category":"TICKET_CATEGORY_ACCESS","priority":"TICKET_PRIORITY_LOW"}' localhost:50051 ticket.v1.TicketService/CreateTicket

### timers-started

- kind: verify
- run: for id in "$normal_id" "$low_id"; do ok=; for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla >/dev/null 2>&1 && { ok=1; break; }; sleep 1; done; [ -n "$ok" ] || exit 1; done

### hand-to-team

- kind: seed
- run: for id in "$normal_id" "$low_id"; do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\",\"team_id\":\"$team\"}" localhost:50051 ticket.v1.TicketService/AssignTicket >/dev/null || exit 1; done

### handed

- kind: verify
- run: for id in "$normal_id" "$low_id"; do ok=; for i in $(seq 90); do grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/alex)" -d "{\"ticket_id\":\"$id\"}" localhost:50055 sla.v1.SlaService/GetTicketSla 2>/dev/null | python3 -c 'import json,os,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("teamId") == os.environ["team"] and d.get("response", {}).get("stopped") else 1)' && { ok=1; break; }; sleep 1; done; [ -n "$ok" ] || exit 1; done
