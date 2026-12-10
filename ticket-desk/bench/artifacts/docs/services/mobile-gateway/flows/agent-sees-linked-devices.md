---
type: flow
slug: agent-sees-linked-devices
title: An agent sees every linked device
---
# An agent sees every linked device

Alex Agent opens Casey's guest network ticket TD-13 on the phone. It links Dana's phone PH-3001.
Casey's own screen of the same ticket leaves that phone out, because Casey may not read it. Staff
may, so Alex sees it.

- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Seeded ticket](../fixtures/seeded-ticket.md) id=TD-13
- start: TD-13 links the phone PH-3001, which Dana holds
- steps:
  - [get-ticket-detail](../http/get-ticket-detail.md)
- end: the ticket screen shows the linked phone's card
- verify: count(subject="$.assets", equals=1)
- verify: json_path(path="$.assets[0].tag", equals="PH-3001")
