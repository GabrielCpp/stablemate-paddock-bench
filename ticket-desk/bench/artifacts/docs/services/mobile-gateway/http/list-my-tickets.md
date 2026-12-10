---
type: endpoint
slug: list-my-tickets
title: list-my-tickets
---
# list-my-tickets

The "My tickets" screen: every ticket the caller opened as a customer, one page at a time. Tickets
an agent handles for someone else are not on it.

The ticket service orders the list: tickets that are not closed or cancelled come first, then
closed and cancelled ones, each group most recently updated first. Each row is a ticket summary
with the status label the phone shows, as [Ticket status](../concepts/ticket-status.md) lists.
Paging follows the rules of [Phone JSON](../concepts/phone-json.md#lists).

The cases sign in as Dana, whose seven seeded tickets no claim of this book changes. In update
order they are TD-14, TD-11, TD-4, TD-2, TD-7, then the closed TD-8 and the cancelled TD-9.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/tickets
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- does: labels every row's status with a label written for the customer
- verify: json_path(path="$.tickets[0].statusLabel", matches="^(Received|Being looked at|In progress|Waiting for you|Resolved|Closed|Cancelled)$")
- response:
  - media: `application/json`
  - body: `{"tickets": [{"id": "TD-14", "title": "Webcam is blurry", "status": "open", "statusLabel": "Received", "priority": "low", "category": "hardware", "slaDue": "2026-10-28T10:00:00Z", "slaBreached": false, "updatedAt": "2026-10-26T08:00:00Z"}], "nextPageToken": "bzox"}`
  - field: `tickets` holds ticket summaries, as [get-home](get-home.md) describes them
  - field: `nextPageToken` is the token of the next page, `""` on the last one
- status: 200 with one page of the caller's tickets
- verify: http_status(code=200, path="/v1/tickets")
- verify: json_path(path="$.tickets[0].id", matches="^TD-[0-9]+$")
- errors: 400 when the page token is not one the list handed out
- verify: http_status(code=400, path="/v1/tickets?page_token=zzz")
- verify: json_path(path="$.message", equals="invalid page token")
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/tickets")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.ListMyTickets` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.ListMyTickets` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::Service.summary` @95099c714128
- code: `repo://zeta/mobile-gateway/domain/labels.go::StatusLabel` @4a3f6b575d4c
- code: `repo://zeta/mobile-gateway/domain/labels.go::EnumName` @4a3f6b575d4c
- detail: [Ticket status](../concepts/ticket-status.md)

## Invocations

### whole-list

- on: [list-my-tickets](list-my-tickets.md)
- trigger: Dana opens "My tickets" and the phone asks for no page size
- does: answers 200 with all seven of Dana's tickets on one page, as the default page holds 25
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets")
- verify: count(subject="$.tickets", equals=7)
- verify: json_path(path="$.nextPageToken", equals="")

### first-page

- on: [list-my-tickets](list-my-tickets.md)
- trigger: Dana's phone asks for pages of three
- does: answers 200 with the three most recently updated tickets and the token of the next page
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets?page_size=3")
- verify: count(subject="$.tickets", equals=3)
- verify: json_path(path="$.tickets[0].id", equals="TD-14")
- verify: json_path(path="$.tickets[2].id", equals="TD-4")
- verify: json_path(path="$.nextPageToken", equals="bzoz")

### next-page

- on: [list-my-tickets](list-my-tickets.md)
- trigger: Dana scrolls past the first page and the phone sends its token back
- does: answers 200 with the rows after the token's offset
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets?page_size=3&page_token=bzoz")
- verify: json_path(path="$.tickets[0].id", equals="TD-2")
- verify: json_path(path="$.tickets[2].status", equals="closed")
- verify: json_path(path="$.nextPageToken", equals="bzo2")

### last-page

- on: [list-my-tickets](list-my-tickets.md)
- trigger: Dana scrolls to the end of the list
- does: answers 200 with the last row and an empty next-page token
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets?page_size=3&page_token=bzo2")
- verify: count(subject="$.tickets", equals=1)
- verify: json_path(path="$.tickets[0].id", equals="TD-9")
- verify: json_path(path="$.tickets[0].statusLabel", equals="Cancelled")
- verify: json_path(path="$.nextPageToken", equals="")

### status-labels

- on: [list-my-tickets](list-my-tickets.md)
- trigger: Dana reads the first page
- does: answers 200 and labels an open, a triaged and an in-progress ticket for the customer
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets?page_size=3")
- verify: json_path(path="$.tickets[0].statusLabel", equals="Received")
- verify: json_path(path="$.tickets[1].statusLabel", equals="Being looked at")
- verify: json_path(path="$.tickets[2].status", equals="in_progress")
- verify: json_path(path="$.tickets[2].statusLabel", equals="In progress")

### enum-names

- on: [list-my-tickets](list-my-tickets.md)
- trigger: Dana reads the newest ticket
- does: answers 200 and names the priority and the category in lowercase without their enum prefix
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/tickets?page_size=1")
- verify: json_path(path="$.tickets[0].priority", equals="low")
- verify: json_path(path="$.tickets[0].category", equals="hardware")
