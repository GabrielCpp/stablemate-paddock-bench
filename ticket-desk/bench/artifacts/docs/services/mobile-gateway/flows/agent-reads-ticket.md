---
type: flow
slug: agent-reads-ticket
title: An agent reads a ticket
---
# An agent reads a ticket

Alex Agent opens Casey's VPN ticket TD-3 on the phone. The ticket service lets staff read the
desk's internal notes, and TD-3 holds one, but the phone shows no internal note to anyone.

- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Seeded ticket](../fixtures/seeded-ticket.md) id=TD-3
- start: TD-3 holds one internal note and no public reply
- steps:
  - [get-ticket-detail](../http/get-ticket-detail.md)
- end: the ticket screen shows no reply
- verify: json_path(path="$.ticket.id", equals="TD-3")
- verify: count(subject="$.comments", equals=0)
