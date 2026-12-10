---
type: endpoint
slug: get-ticket-detail
title: get-ticket-detail
---
# get-ticket-detail

One ticket's screen: its summary, description, assignee, the replies the customer may read, its
files, both SLA timers, the devices it is about, and whether the caller may still reply or reopen.

The gateway reads the ticket and its replies from the ticket service, so a caller sees only a
ticket the ticket service lets them read. It then shapes the screen:

1. It drops every internal reply, even for an agent. The phone never shows the desk's internal
   notes.
2. It names each reply's author through the user service, `IT support` when the author has no
   profile, and marks the caller's own replies `mine`.
3. It gathers the files the ticket holds and the files its replies name. A file a reply names sits
   under that reply. Every other file sits in the ticket's own `attachments`. A file is
   `downloadable` once its upload is complete and the scan judged it `clean`.
4. It reads both SLA timers from the SLA service. When the SLA service has no timers for the
   ticket, the timers the ticket itself carries stand in.
5. It reads each linked device from the asset service and leaves out a device the caller may not
   read.
6. It derives `canComment` and `canReopen` from the status, as
   [Ticket status](../concepts/ticket-status.md) lists.

The cases sign in as Casey. [An agent reads a ticket](../flows/agent-reads-ticket.md) and
[An agent sees every linked device](../flows/agent-sees-linked-devices.md) show what changes for
staff.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/tickets/{ticket_id}
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Seeded ticket](../fixtures/seeded-ticket.md) id=TD-12
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)
- fixture: [Cancelled phone ticket](../fixtures/phone-cancelled-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"ticket": {"id": "TD-5", "title": "Second monitor not detected", "status": "pending_customer", "statusLabel": "Waiting for you", "priority": "normal", "category": "hardware", "slaDue": "2026-10-27T15:00:00Z", "slaBreached": false, "updatedAt": "2026-10-26T01:02:03Z"}, "description": "The second screen stays dark after the dock update.", "assigneeName": "Alex Agent", "comments": [{"id": "TD-5-c1", "authorName": "Alex Agent", "body": "Which dock model do you have?", "mine": false, "attachments": [], "createdAt": "2026-10-25T23:02:03Z"}], "attachments": [{"id": "AT-3", "fileName": "setup.exe", "contentType": "application/x-msdownload", "size": "2", "scanStatus": "blocked", "downloadable": false}], "sla": {"responseDue": "2026-10-25T15:00:00Z", "resolutionDue": "2026-10-28T09:00:00Z", "paused": true, "responseBreached": false, "resolutionBreached": false, "resolutionRemainingMinutes": "480"}, "assets": [{"id": "AS-6", "tag": "MN-2001", "kind": "monitor", "model": "UltraSharp 27", "status": "assigned", "location": "Paris HQ, desk 4B", "warrantyEnd": "2026-11-24T09:00:00Z"}], "canComment": true, "canReopen": false}`
  - field: `comments` holds the public replies, oldest first, each with `id`, `authorName`, `body`, `mine`, its own `attachments` and `createdAt`
  - field: `attachments` holds the files no reply names, each with `id`, `fileName`, `contentType`, `size`, `scanStatus` and `downloadable`
  - field: `sla` holds `responseDue`, `resolutionDue`, `paused`, `responseBreached`, `resolutionBreached` and `resolutionRemainingMinutes`
  - field: `assets` holds device cards, each with `id`, `tag`, `kind`, `model`, `status`, `location` and `warrantyEnd`
- status: 200 with the ticket's screen, its status labelled for the customer
- verify: http_status(code=200, path="/v1/tickets/@seeded-ticket.ticket_id")
- verify: json_path(path="$.ticket.id", matches="^TD-[0-9]+$")
- verify: json_path(path="$.ticket.statusLabel", matches="^(Received|Being looked at|In progress|Waiting for you|Resolved|Closed|Cancelled)$")
- errors: 403 when the ticket belongs to another customer
- verify: http_status(code=403, path="/v1/tickets/TD-2")
- verify: json_path(path="$.message", equals="you cannot read ticket TD-2")
- errors: 404 when no ticket has that id
- verify: http_status(code=404, path="/v1/tickets/TD-404")
- verify: json_path(path="$.message", equals="ticket TD-404 not found")
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/tickets/TD-5")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.GetTicketDetail` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.GetTicketDetail` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::Service.attachments` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::Service.slaInfo` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::attachmentInfo` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::assetCard` @95099c714128
- code: `repo://zeta/mobile-gateway/domain/labels.go::CanComment` @4a3f6b575d4c
- code: `repo://zeta/mobile-gateway/domain/labels.go::CanReopen` @4a3f6b575d4c
- detail: [Ticket status](../concepts/ticket-status.md)

## Invocations

### assigned-ticket

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-12, which Morgan Lead works
- does: answers 200 with the description and the assignee's name
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-12")
- verify: json_path(path="$.description", equals="I need a PDF editor for contracts.")
- verify: json_path(path="$.assigneeName", equals="Morgan Lead")

### unassigned-ticket

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens a ticket nobody took on yet
- does: answers 200 with an empty assignee name
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/@fresh-ticket.ticket_id")
- verify: json_path(path="$.assigneeName", equals="")
- verify: count(subject="$.comments", equals=0)

### public-reply

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-10, where Blair Agent replied
- does: answers 200 with the public reply, its author's name, and not marked as Casey's own
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-10")
- verify: count(subject="$.comments", equals=1)
- verify: json_path(path="$.comments[0].authorName", equals="Blair Agent")
- verify: json_path(path="$.comments[0].body", equals="Access point firmware is outdated.")
- verify: json_path(path="$.comments[0].mine", equals=false)

### internal-note-hidden

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-3, which holds only an internal note of the desk
- does: answers 200 with no reply
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-3")
- verify: count(subject="$.comments", equals=0)
- verify: json_path(path="$.ticket.statusLabel", equals="Being looked at")

### blocked-file

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-5, which holds a file the scan blocked
- does: answers 200 and marks the blocked file as not downloadable
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-5")
- verify: count(subject="$.attachments", equals=1)
- verify: json_path(path="$.attachments[0].fileName", equals="setup.exe")
- verify: json_path(path="$.attachments[0].scanStatus", equals="blocked")
- verify: json_path(path="$.attachments[0].downloadable", equals=false)

### clean-file

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-1, which holds Casey's clean screenshot
- does: answers 200 and marks the uploaded clean file as downloadable, with its size in bytes as a string
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-1")
- verify: json_path(path="$.attachments[0].id", equals="AT-1")
- verify: json_path(path="$.attachments[0].contentType", equals="image/png")
- verify: json_path(path="$.attachments[0].size", equals="9")
- verify: json_path(path="$.attachments[0].downloadable", equals=true)

### held-device

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-6, about Casey's laptop LT-1005
- does: answers 200 and shows the linked device Casey holds as a device card
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-6")
- verify: count(subject="$.assets", equals=1)
- verify: json_path(path="$.assets[0].tag", equals="LT-1005")
- verify: json_path(path="$.assets[0].kind", equals="laptop")
- verify: json_path(path="$.assets[0].status", equals="in_repair")

### foreign-device

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-13, which links Dana's phone PH-3001
- does: answers 200 and leaves out the linked device Casey may not read
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-13")
- verify: count(subject="$.assets", equals=0)

### timer-paused

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-5, which waits for Casey's answer
- does: answers 200 and shows the resolution timer paused while the ticket waits for the customer
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-5")
- verify: json_path(path="$.ticket.statusLabel", equals="Waiting for you")
- verify: json_path(path="$.sla.paused", equals=true)

### timer-running

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-6, which the desk works
- does: answers 200 and shows the resolution timer running while the desk works the ticket
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-6")
- verify: json_path(path="$.sla.paused", equals=false)

### open-ticket-actions

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-1, which waits for the desk
- does: answers 200 and lets Casey reply to the open ticket, and not reopen it
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-1")
- verify: json_path(path="$.ticket.statusLabel", equals="Received")
- verify: json_path(path="$.canComment", equals=true)
- verify: json_path(path="$.canReopen", equals=false)

### resolved-ticket-actions

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens TD-13, which the desk resolved
- does: answers 200 and lets Casey reopen the resolved ticket, and still reply to it
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/TD-13")
- verify: json_path(path="$.ticket.statusLabel", equals="Resolved")
- verify: json_path(path="$.canReopen", equals=true)
- verify: json_path(path="$.canComment", equals=true)

### cancelled-ticket-actions

- on: [get-ticket-detail](get-ticket-detail.md)
- trigger: Casey opens a ticket the desk cancelled
- does: answers 200 and lets Casey neither reply to nor reopen the cancelled ticket
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Cancelled phone ticket](../fixtures/phone-cancelled-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets/@phone-cancelled-ticket.cancelled_ticket_id")
- verify: json_path(path="$.ticket.statusLabel", equals="Cancelled")
- verify: json_path(path="$.canComment", equals=false)
- verify: json_path(path="$.canReopen", equals=false)
