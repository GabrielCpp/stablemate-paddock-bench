---
type: fixture
slug: five-open-tickets
title: Five open tickets
---
# Five open tickets

Ada Admin opens five tickets from the phone. Ada had none before, so Ada now has exactly five open
tickets.

- lifetime: scenario

## Steps

### open-five

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/admin) || exit 1; for n in 1 2 3 4 5; do curl -fsS -o /dev/null -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d "{\"title\":\"Desk lamp $n flickers\",\"category\":\"hardware\"}" http://127.0.0.1:47080/v1/tickets || exit 1; done
