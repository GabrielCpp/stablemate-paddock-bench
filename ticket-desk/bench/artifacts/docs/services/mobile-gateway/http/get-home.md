---
type: endpoint
slug: get-home
title: get-home
---
# get-home

The phone's start screen. It says who is signed in, lists up to five of their open tickets, counts
their unread notifications and the devices they hold, and shows the three newest help articles.

The gateway reads the caller's profile, then the first 20 tickets of the caller's own list, in the
order [list-my-tickets](list-my-tickets.md) gives. It keeps the tickets whose status is open in the
sense of [Ticket status](../concepts/ticket-status.md) and stops at five. It then reads the unread
count of the inbox, counts the devices the caller holds, and sorts the published articles newest
update first to keep three.

The cases below sign in as Casey, who has six open tickets. [Dana's home](../flows/dana-home.md)
shows a caller with four, [Ada's home](../flows/ada-home.md) one with exactly five, and
[Alex's inbox badge](../flows/alex-home-badge.md) a caller with unread notifications.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/home
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- does: never lists a resolved, closed or cancelled ticket among the open ones
- verify: count(subject="$.openTickets[?(@.status=='resolved')]", equals=0)
- does: shows exactly three articles, as the desk always has more than three published
- verify: count(subject="$.newestArticles", equals=3)
- response:
  - media: `application/json`
  - body: `{"displayName": "Casey Customer", "openTickets": [{"id": "TD-5", "title": "Second monitor not detected", "status": "pending_customer", "statusLabel": "Waiting for you", "priority": "normal", "category": "hardware", "slaDue": "2026-10-27T15:00:00Z", "slaBreached": false, "updatedAt": "2026-10-26T01:02:03Z"}], "unreadCount": 0, "assetCount": 4, "newestArticles": [{"id": "KB-6", "title": "Request access to a shared folder", "category": "access", "helpful": 4, "updatedAt": "2026-10-23T09:00:00Z"}]}`
  - field: `openTickets` holds ticket summaries, each with `id`, `title`, `status`, `statusLabel`, `priority`, `category`, `slaDue`, `slaBreached` and `updatedAt`
  - field: `newestArticles` holds article summaries, each with `id`, `title`, `category`, `helpful` and `updatedAt`
- status: 200 with the home screen of the signed-in caller
- verify: http_status(code=200, path="/v1/home")
- verify: json_path(path="$.assetCount", matches="^[0-9]+$")
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/home")
- verify: json_path(path="$.message", equals="missing credentials")
- code: `repo://zeta/mobile-gateway/server/server.go::Server.GetHome` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.GetHome` @95099c714128
- code: `repo://zeta/mobile-gateway/domain/labels.go::Open` @4a3f6b575d4c
- code: `repo://zeta/mobile-gateway/rest/rest.go::NewHandler` @d5451fc9f311
- code: `repo://zeta/mobile-gateway/app/container.go::NewContainer` @2ad12b82d384
- code: `repo://zeta/mobile-gateway/app/commands.go::NewRootCmd` @670f1f04f9c0
- detail: [The caller](../concepts/caller.md)

## Invocations

### casey-opens-home

Casey has six open tickets: TD-5, TD-3, TD-10, TD-1, TD-6 and TD-12. Casey holds four devices, and
nobody has written to Casey's inbox.

- on: [get-home](get-home.md)
- trigger: Casey opens the app
- does: answers 200 with Casey's name, five of the six open tickets, the four devices and an empty inbox count
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/home")
- verify: json_path(path="$.displayName", equals="Casey Customer")
- verify: count(subject="$.openTickets", equals=5)
- verify: json_path(path="$.assetCount", equals=4)
- verify: json_path(path="$.unreadCount", equals=0)

### home-after-a-fix

The desk resolved one of Casey's tickets a moment ago, so it is Casey's most recently updated
ticket.

- on: [get-home](get-home.md)
- trigger: Casey opens the app after the desk resolved a ticket
- does: answers 200 and leaves the resolved ticket off the open tickets
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Resolved phone ticket](../fixtures/phone-resolved-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/home")
- verify: json_path(path="$.openTickets[0].status", matches="^(open|triaged|in_progress|pending_customer)$")
- verify: count(subject="$.openTickets", equals=5)

### home-after-a-new-article

An agent published an article a moment ago.

- on: [get-home](get-home.md)
- trigger: Casey opens the app after an agent published an article
- does: answers 200 and shows the new article first among the newest articles
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Published article](../fixtures/published-article.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/home")
- verify: json_path(path="$.newestArticles[0].title", equals="Clean the keyboard tray")
- verify: json_path(path="$.newestArticles[0].helpful", equals=0)
