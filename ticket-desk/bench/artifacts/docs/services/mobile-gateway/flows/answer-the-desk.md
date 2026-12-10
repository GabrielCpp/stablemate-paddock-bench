---
type: flow
slug: answer-the-desk
title: Answer the desk
---
# Answer the desk

The desk asked Casey a question about the docking station and set the ticket to wait for Casey.
Casey replies from the phone, then looks at "My tickets": the desk is working the ticket again.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Ticket waiting for Casey](../fixtures/waiting-ticket.md)
- start: the ticket waits for Casey's answer and holds no reply yet
- steps:
  - [add-comment](../http/add-comment.md)
  - [list-my-tickets](../http/list-my-tickets.md)
- end: the ticket Casey answered tops the list, back in progress
- verify: json_path(path="$.tickets[0].id", equals="@waiting-ticket.ticket_id")
- verify: json_path(path="$.tickets[0].statusLabel", equals="In progress")
