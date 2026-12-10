---
type: endpoint
slug: reopen-ticket
title: reopen-ticket
---
# reopen-ticket

The "This did not fix it" button on a resolved ticket. The ticket goes back to `open`, waiting for
the desk again, and the answer is its summary.

The ticket service lets only the ticket's customer reopen it, only while it is resolved, and only
within 7 days of the moment it was resolved. The route reads no body.

The claims sign in as Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/tickets/{ticket_id}:reopen
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Resolved phone ticket](../fixtures/phone-resolved-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "TD-16", "title": "Headset crackles on calls", "status": "open", "statusLabel": "Received", "priority": "low", "category": "hardware", "slaDue": null, "slaBreached": false, "updatedAt": "2026-10-26T10:05:00.123456789Z"}`
  - field: the body is the reopened ticket's summary, as [get-home](get-home.md) describes it
- status: 200 with the ticket back in `open`, labelled `Received`
- arrange: no_body()
- verify: http_status(code=200, path="/v1/tickets/@phone-resolved-ticket.ticket_id:reopen")
- verify: json_path(path="$.status", equals="open")
- verify: json_path(path="$.statusLabel", equals="Received")
- errors: 400 when the ticket is no longer resolved, as the ticket just reopened above is
- arrange: no_body()
- verify: http_status(code=400, path="/v1/tickets/@phone-resolved-ticket.ticket_id:reopen")
- verify: json_path(path="$.message", matches="^ticket TD-[0-9]+ cannot be reopened$")
- errors: 400 when the ticket waits for the customer rather than being resolved
- arrange: no_body()
- verify: http_status(code=400, path="/v1/tickets/TD-5:reopen")
- verify: json_path(path="$.message", equals="ticket TD-5 cannot be reopened")
- errors: 403 when the ticket belongs to another customer
- arrange: no_body()
- verify: http_status(code=403, path="/v1/tickets/TD-7:reopen")
- verify: json_path(path="$.message", equals="you cannot read ticket TD-7")
- errors: 404 when no ticket has that id
- arrange: no_body()
- verify: http_status(code=404, path="/v1/tickets/TD-404:reopen")
- verify: json_path(path="$.message", equals="ticket TD-404 not found")
- auth: a signed-in caller who is the ticket's customer
- arrange: no_body()
- verify: http_status(code=401, path="/v1/tickets/TD-5:reopen")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.ReopenTicket` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.ReopenTicket` @95099c714128
- detail: [Ticket status](../concepts/ticket-status.md)
- moves: [Ticket resolved](mobile-gateway.md#ticket-resolved) to [Ticket received](mobile-gateway.md#ticket-received)
