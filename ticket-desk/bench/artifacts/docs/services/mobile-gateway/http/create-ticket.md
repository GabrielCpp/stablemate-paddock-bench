---
type: endpoint
slug: create-ticket
title: create-ticket
---
# create-ticket

The "New ticket" form. The caller describes a problem, picks a category and a priority, and may
link devices they hold and files they uploaded. The answer is the new ticket's summary and up to
three help articles that may already solve the problem.

The gateway reads the form leniently, so an old phone never fails on a spelling:

- It reads `category` and `priority` in any letter case.
- A category it does not know becomes `other`.
- A priority it does not know, or none, becomes `normal`.

It asks the knowledge service for suggestions before it creates the ticket. When the knowledge
service fails, the ticket is still created, with no suggestions. The ticket service then applies
its own rules: the title, trimmed, must hold 1 to 200 characters, a customer may choose only `low`
or `normal`, and each linked device must exist and be readable by the caller. A new ticket starts
`open`. The ticket's id is the next `TD-<n>`.

The cases sign in as Casey, and each case that succeeds opens one more ticket of Casey's.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/tickets
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Device id lists](../fixtures/device-ids.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"ticket": {"id": "TD-15", "title": "Printer shows a paper jam", "status": "open", "statusLabel": "Received", "priority": "low", "category": "hardware", "slaDue": null, "slaBreached": false, "updatedAt": "2026-10-26T10:00:00.123456789Z"}, "suggestions": [{"id": "KB-3", "title": "My laptop will not start", "category": "hardware", "helpful": 9, "updatedAt": "2026-10-21T10:00:00Z"}]}`
  - field: `ticket` is the new ticket's summary, as [get-home](get-home.md) describes it
  - field: `suggestions` holds up to three article summaries
- status: 200 with the new ticket, received and waiting for the desk
- arrange: body(field="title", value="Printer shows a paper jam")
- arrange: body(field="description", value="The floor printer stops on every job.")
- arrange: body(field="category", value="hardware")
- arrange: body(field="priority", value="low")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.status", equals="open")
- verify: json_path(path="$.ticket.statusLabel", equals="Received")
- capture: ticket_id from $.ticket.id
- errors: 400 when the title is longer than 200 characters, as a title of 201 is
- arrange: body(field="title", value="abcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijk")
- arrange: body(field="category", value="other")
- verify: http_status(code=400, path="/v1/tickets")
- verify: json_path(path="$.message", equals="title is longer than 200 characters")
- errors: 400 when the title holds only spaces
- arrange: body(field="title", value="   ")
- arrange: body(field="category", value="other")
- verify: http_status(code=400, method="POST", path="/v1/tickets")
- verify: json_path(path="$.message", equals="title is required")
- errors: 403 when a customer chooses the priority `high`
- arrange: body(field="title", value="Everything is down")
- arrange: body(field="category", value="network")
- arrange: body(field="priority", value="high")
- verify: http_status(code=403, path="/v1/tickets")
- verify: json_path(path="$.message", equals="customers may choose low or normal priority")
- errors: 403 when a linked device is held by someone else
- arrange: body(field="title", value="Borrowed laptop is slow")
- arrange: body(field="category", value="hardware")
- arrange: body(field="asset_ids", value="@device-ids.foreign")
- verify: http_status(code=403, method="POST", path="/v1/tickets")
- verify: json_path(path="$.message", equals="you cannot read asset AS-2")
- errors: 404 when a linked device does not exist
- arrange: body(field="title", value="Unknown laptop is slow")
- arrange: body(field="category", value="hardware")
- arrange: body(field="asset_ids", value="@device-ids.unknown")
- verify: http_status(code=404, path="/v1/tickets")
- verify: json_path(path="$.message", equals="asset AS-404 not found")
- auth: a signed-in caller of any role
- arrange: body(field="title", value="Printer shows a paper jam")
- arrange: body(field="category", value="hardware")
- verify: http_status(code=401, path="/v1/tickets")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.CreateTicket` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.CreateTicket` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::Service.suggestions` @95099c714128
- code: `repo://zeta/mobile-gateway/domain/labels.go::EnumValue` @4a3f6b575d4c
- detail: [Ticket status](../concepts/ticket-status.md)
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

## Invocations

### title-with-spaces

- on: [create-ticket](create-ticket.md)
- trigger: Casey sends a title with spaces around it
- does: answers 200 and trims the spaces around the title
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="   Laptop fan is loud   ")
- arrange: body(field="category", value="hardware")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.title", equals="Laptop fan is loud")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### unknown-category

- on: [create-ticket](create-ticket.md)
- trigger: an old phone sends a category the gateway does not know
- does: answers 200 and files the ticket under the category `other`
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="Printer prints blank pages")
- arrange: body(field="category", value="printer")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.category", equals="other")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### category-in-capitals

- on: [create-ticket](create-ticket.md)
- trigger: a phone sends the category in capitals
- does: answers 200 and reads the category in capitals as the same category
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="Cannot reach the intranet")
- arrange: body(field="category", value="NETWORK")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.category", equals="network")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### unknown-priority

- on: [create-ticket](create-ticket.md)
- trigger: an old phone sends a priority the gateway does not know
- does: answers 200 and gives the ticket the priority `normal`
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="Spreadsheet macro fails")
- arrange: body(field="category", value="software")
- arrange: body(field="priority", value="urgent")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.priority", equals="normal")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### normal-priority

- on: [create-ticket](create-ticket.md)
- trigger: Casey picks the priority `normal`, the highest a customer may choose
- does: answers 200 and keeps the priority `normal`
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="Sticker on the laptop lid peels")
- arrange: body(field="category", value="hardware")
- arrange: body(field="priority", value="NORMAL")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.priority", equals="normal")
- verify: json_path(path="$.ticket.title", equals="Sticker on the laptop lid peels")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### suggestions

- on: [create-ticket](create-ticket.md)
- trigger: Casey reports a VPN problem
- does: answers 200 with three published articles that match the title and the category, best match first
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="VPN keeps dropping")
- arrange: body(field="category", value="network")
- verify: http_status(code=200, path="/v1/tickets")
- verify: count(subject="$.suggestions", equals=3)
- verify: json_path(path="$.suggestions[0].id", equals="KB-2")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### held-device

- on: [create-ticket](create-ticket.md)
- trigger: Casey links the laptop LT-1001 to the new ticket
- does: answers 200 and opens the ticket with the device Casey holds linked
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Device id lists](../fixtures/device-ids.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="Laptop hinge is loose")
- arrange: body(field="category", value="hardware")
- arrange: body(field="asset_ids", value="@device-ids.held")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.title", equals="Laptop hinge is loose")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### title-of-199

- on: [create-ticket](create-ticket.md)
- trigger: Casey sends a title of 199 characters
- does: answers 200 and keeps the whole title
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="abcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghi")
- arrange: body(field="category", value="other")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.title", matches="^(abcdefghij){19}abcdefghi$")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

### title-of-200

- on: [create-ticket](create-ticket.md)
- trigger: Casey sends a title of exactly 200 characters
- does: answers 200 and keeps the whole title
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="abcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghijabcdefghij")
- arrange: body(field="category", value="other")
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.ticket.title", matches="^(abcdefghij){20}$")
- capture: ticket_id from $.ticket.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)
