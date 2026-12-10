---
type: flow
slug: open-a-ticket
title: Open a ticket
---
# Open a ticket

The floor printer jams on every job. Casey starts a new ticket: the phone suggests articles while
Casey types the title, and Casey sends the form anyway.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- start: Casey is signed in and has not reported the printer yet
- steps:
  - [suggest-articles](../http/suggest-articles.md)
  - [create-ticket](../http/create-ticket.md)
- end: a new hardware ticket of low priority waits for the desk, with three suggested articles
- verify: json_path(path="$.ticket.statusLabel", equals="Received")
- verify: json_path(path="$.ticket.priority", equals="low")
- verify: count(subject="$.suggestions", equals=3)
