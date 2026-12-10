---
type: endpoint
slug: add-comment
title: add-comment
---
# add-comment

The reply box under a ticket. The caller writes to the desk and may attach files they uploaded.
The answer is the reply as the ticket screen shows it.

The ticket service checks that the caller may read the ticket and is its customer or its
assignee, that the ticket is neither closed nor cancelled, and that the reply, trimmed, holds 1 to
4000 characters. A reply from the customer to a ticket that waits for them moves the ticket back
to `in_progress`, as [Answer the desk](../flows/answer-the-desk.md) shows. The gateway names the
author with the name the caller's token carries, marks the reply `mine`, and lists the files the
reply names that the caller may see.

The cases sign in as Casey and reply to tickets Casey opened for the purpose. The main case answers
a ticket that waits for Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/tickets/{ticket_id}/comments
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Ticket waiting for Casey](../fixtures/waiting-ticket.md)
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)
- fixture: [Cancelled phone ticket](../fixtures/phone-cancelled-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "0193f1c2-7a4e-7c3b-9a51-2f6d8e0b4c11", "authorName": "Casey Customer", "body": "Thanks, it happens every morning.", "mine": true, "attachments": [], "createdAt": "2026-10-26T10:02:00.123456789Z"}`
  - field: `attachments` holds the files the reply names, as [get-ticket-detail](get-ticket-detail.md) describes them
- status: 200 with the reply, marked as the caller's own and signed with their name
- arrange: body(field="body", value="Thanks, it happens every morning.")
- verify: http_status(code=200, path="/v1/tickets/@waiting-ticket.ticket_id/comments")
- verify: json_path(path="$.mine", equals=true)
- verify: json_path(path="$.authorName", equals="Casey Customer")
- errors: 400 when the reply holds only spaces
- arrange: body(field="body", value="   ")
- verify: http_status(code=400, path="/v1/tickets/@fresh-ticket.ticket_id/comments")
- verify: json_path(path="$.message", equals="comment text is required")
- errors: 400 when the ticket is cancelled
- arrange: body(field="body", value="Is anyone looking at this?")
- verify: http_status(code=400, path="/v1/tickets/@phone-cancelled-ticket.cancelled_ticket_id/comments")
- verify: json_path(path="$.message", matches="^ticket TD-[0-9]+ is cancelled$")
- errors: 403 when the ticket belongs to another customer
- arrange: body(field="body", value="Is anyone looking at this?")
- verify: http_status(code=403, path="/v1/tickets/TD-2/comments")
- verify: json_path(path="$.message", equals="you cannot read ticket TD-2")
- errors: 404 when no ticket has that id
- arrange: body(field="body", value="Is anyone looking at this?")
- verify: http_status(code=404, path="/v1/tickets/TD-404/comments")
- verify: json_path(path="$.message", equals="ticket TD-404 not found")
- auth: a signed-in caller of any role
- arrange: body(field="body", value="Is anyone looking at this?")
- verify: http_status(code=401, path="/v1/tickets/TD-2/comments")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.AddComment` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.AddComment` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::caller` @95099c714128
- detail: [Ticket status](../concepts/ticket-status.md)
- moves: [No replies](mobile-gateway.md#no-replies) to [Reply posted](mobile-gateway.md#reply-posted)

## Invocations

### reply-with-spaces

- on: [add-comment](add-comment.md)
- trigger: Casey sends a reply with spaces around it
- does: answers 200 and trims the spaces around the reply
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="body", value="   It still skips when I scroll.   ")
- verify: http_status(code=200, path="/v1/tickets/@fresh-ticket.ticket_id/comments")
- verify: json_path(path="$.body", equals="It still skips when I scroll.")
- moves: to [Reply posted](mobile-gateway.md#reply-posted)
