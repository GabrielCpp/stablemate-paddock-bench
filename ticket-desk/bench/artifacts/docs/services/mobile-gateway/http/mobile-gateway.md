---
type: server
slug: mobile-gateway
title: Mobile gateway REST API
---
# Mobile gateway REST API

The phone app of the IT support desk talks to this server and to nothing else. A customer opens
it to see their tickets, open a new one, attach a photo, answer an agent, read the help articles,
check the devices the company lent them, read their inbox and choose how they are told about
changes. The gateway owns no data. Each route reads or writes the desk's domain services (tickets,
users, notifications, devices, SLA timers, articles and attachments) and shapes their answer into
what one phone screen needs.

Every route answers JSON in the layout [Phone JSON](../concepts/phone-json.md) describes, and every
route needs the caller's bearer token, as [The caller](../concepts/caller.md) explains. The
gateway passes that token on to each domain service it calls, so a caller sees and changes only
what those services let that person see and change. Ticket statuses, the labels the phone shows
for them and the actions each one allows are in [Ticket status](../concepts/ticket-status.md).

The server also answers `GET /healthz` without a token. It says
`{"service":"mobile-gateway","status":"SERVING"}` with 200 once the gateway's own gRPC side reports
serving, and `NOT_SERVING` with 503 otherwise. The [local stack runbook](../ops/local-stack.md)
brings the gateway up with every service it calls and waits on that route.

The same binary carries two operator commands that are not part of this surface: `seed`, which
prints `seeded 0 rows` because the gateway owns no data, and `get <ticket-id>`, which prints a
ticket detail screen as the service account.

- code: `repo://zeta/mobile-gateway/rest/rest.go::NewHandler` @d5451fc9f311
- code: `repo://zeta/mobile-gateway/app/container.go::Container.ServeRunner` @2ad12b82d384
- contract: `repo://zeta/proto/mobilegateway/`
- detail: [Phone JSON](../concepts/phone-json.md)
- entry-url: http://127.0.0.1:47080
- health-path: /healthz
- identity: mobile-gateway

## Journeys

- [Follow my tickets](../flows/follow-my-tickets.md): the home screen, the ticket list, one
  ticket and the download of its screenshot.
- [Dana's home](../flows/dana-home.md): a home screen with fewer than five open tickets.
- [Ada's home](../flows/ada-home.md): a home screen with exactly five open tickets.
- [Alex's inbox badge](../flows/alex-home-badge.md): the unread count on the home screen.
- [Open a ticket](../flows/open-a-ticket.md): suggestions while typing, then the new ticket.
- [Answer the desk](../flows/answer-the-desk.md): a reply to a ticket that waits for the customer.
- [An agent reads a ticket](../flows/agent-reads-ticket.md): no internal note, even for staff.
- [An agent sees every linked device](../flows/agent-sees-linked-devices.md): staff read every
  device a ticket links.
- [Start an attachment](../flows/start-an-attachment.md): the phone asks where to send a file.
- [Finish an upload](../flows/finish-an-upload.md): the phone says the file is in storage.
- [Reopen a resolved ticket](../flows/reopen-a-ticket.md): the fix did not hold.
- [Read the help articles](../flows/read-the-help.md): search, read one, vote on it.
- [Report a broken device](../flows/report-a-device.md): my devices, one device, a ticket for it.
- [Report with a title](../flows/report-with-a-title.md): a device report that carries its own title.
- [Clear my inbox](../flows/clear-my-inbox.md): the inbox, one item read, everything read.
- [Mark everything read](../flows/mark-everything-read.md): one tap clears every unread message.
- [Turn on push](../flows/turn-on-push.md): the phone registers for push messages.
- [Tune my notifications](../flows/tune-notifications.md): read and change the channel choices.
- [Alex's settings](../flows/alex-preferences.md): the default channel choices of an agent.

## Endpoints

- [get-home](get-home.md)
- [list-my-tickets](list-my-tickets.md)
- [get-ticket-detail](get-ticket-detail.md)
- [create-ticket](create-ticket.md)
- [suggest-articles](suggest-articles.md)
- [add-comment](add-comment.md)
- [reopen-ticket](reopen-ticket.md)
- [start-attachment-upload](start-attachment-upload.md)
- [complete-attachment-upload](complete-attachment-upload.md)
- [get-attachment-url](get-attachment-url.md)
- [search-knowledge](search-knowledge.md)
- [get-article](get-article.md)
- [rate-article](rate-article.md)
- [list-my-assets](list-my-assets.md)
- [get-asset](get-asset.md)
- [report-asset-problem](report-asset-problem.md)
- [list-notifications](list-notifications.md)
- [mark-read](mark-read.md)
- [mark-all-read](mark-all-read.md)
- [register-device](register-device.md)
- [get-preferences](get-preferences.md)
- [set-preferences](set-preferences.md)

## Data states

### Ticket received

A ticket waits for the desk to look at it. A new ticket starts here, and a reopened one comes back
here.

- of: ticket
- observe: [get-ticket-detail](get-ticket-detail.md)
- verify: json_path(path="$.ticket.status", equals="open")

### Ticket resolved

The desk marked the ticket fixed. Only now can its customer reopen it.

- of: ticket
- observe: [get-ticket-detail](get-ticket-detail.md)
- verify: json_path(path="$.ticket.status", equals="resolved")
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Resolved phone ticket](../fixtures/phone-resolved-ticket.md)

### No replies

Nobody has written on the ticket yet.

- of: conversation
- observe: [get-ticket-detail](get-ticket-detail.md)
- verify: json_path(path="$.comments[0].mine", absent=true)
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)

### Reply posted

The caller replied first on the ticket.

- of: conversation
- observe: [get-ticket-detail](get-ticket-detail.md)
- verify: json_path(path="$.comments[0].mine", equals=true)

### Notification read

The newest item of the caller's inbox is read. A message reaches the inbox unread, and only the
caller's own action makes it read.

- of: notification
- observe: [list-notifications](list-notifications.md)
- verify: json_path(path="$.items[0].read", equals=true)

### Article without votes

Nobody has voted on the article yet.

- of: rating
- observe: [get-article](get-article.md)
- verify: json_path(path="$.helpful", equals=0)
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Published article](../fixtures/published-article.md)

### Article with a helpful vote

One reader found the article helpful.

- of: rating
- observe: [get-article](get-article.md)
- verify: json_path(path="$.helpful", equals=1)

### French preferences

The caller reads the desk in French, on Montreal time.

- of: preferences
- observe: [get-preferences](get-preferences.md)
- verify: json_path(path="$.locale", equals="fr")
