---
type: flow
slug: reopen-a-ticket
title: Reopen a resolved ticket
---
# Reopen a resolved ticket

The desk marked Casey's headset ticket resolved, but the headset still crackles. Casey taps "This
did not fix it", and the ticket waits for the desk again.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Resolved phone ticket](../fixtures/phone-resolved-ticket.md)
- start: Casey's ticket is resolved
- steps:
  - [reopen-ticket](../http/reopen-ticket.md)
- end: the ticket is received again
- verify: json_path(path="$.id", equals="@phone-resolved-ticket.ticket_id")
- verify: json_path(path="$.statusLabel", equals="Received")
