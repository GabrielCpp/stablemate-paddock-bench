---
type: rpc
slug: list-notifications
title: list-notifications
---
# list-notifications

A signed-in person reads a page of their own inbox, newest first, read and unread alike. The
server reads every [notification](../concepts/notification.md) stored under the caller's login,
newest first, and cuts one page from it as [paging](../concepts/paging.md) explains. Nobody can
read another person's inbox through it.

The dispatcher wrote each entry, as [dispatch](../concepts/dispatch.md) explains. So the claims
below also hold it to the record it writes: the id, the kind, the title, the body, the recipient,
the ticket, the channels it chose and the read flag. The reply leaves out a field that holds its
default, so an unread entry carries no `read` and a page with nothing after it carries no
`nextPageToken`.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/ListNotifications
- streaming: unary
- fixture: admin-inbox — two notifications in `admin`'s inbox, the second newer
- does:
  - stores the kind, the recipient and an RFC 3339 UTC creation time on each entry, and leaves it unread
- verify: json_path(path="notifications[0].kind", equals="report.ready")
- verify: json_path(path="notifications[0].recipientId", equals="admin")
- verify: json_path(path="notifications[0].read", absent=true)
- verify: json_path(path="notifications[0].createdAt", matches="^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]+)?Z$")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: no_body()
- does:
  - picks in-app delivery alone for a person with no registered phone, even when they want push for the kind
- verify: json_path(path="notifications[0].channels[0]", equals="in_app")
- verify: count(subject="$.notifications[0].channels", equals=1)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: no_body()
- does:
  - a page of size 1 holds the newest entry and the token `bzox`, which opens the next page at offset 1
- verify: count(subject="$.notifications", equals=1)
- verify: json_path(path="notifications[0].id", equals="@admin-inbox.last_id")
- verify: json_path(path="nextPageToken", equals="bzox")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="page_size", value=1)
- does:
  - the token `bzox` with a page size of 1 answers the second newest entry
- verify: count(subject="$.notifications", equals=1)
- verify: json_path(path="notifications[0].id", equals="@admin-inbox.first_id")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="page_size", value=1)
- arrange: body(field="page_token", value="bzox")
- does:
  - picks in-app, push and SMS delivery, in that order, for a customer with a registered phone and a phone number on a ticket notice, and hands the SMS and the push to the providers
- verify: json_path(path="notifications[0].id", equals="@casey-ticket-notice.last_id")
- verify: json_path(path="notifications[0].channels[0]", equals="in_app")
- verify: json_path(path="notifications[0].channels[1]", equals="push")
- verify: json_path(path="notifications[0].channels[2]", equals="sms")
- fixture: casey-ticket-notice — a `ticket.comment` notification for `casey`
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: no_body()
- does:
  - picks in-app delivery alone once the person removed their only phone, though they want push for the kind
- verify: json_path(path="notifications[0].id", equals="@morgan-unregistered-notice.last_id")
- verify: json_path(path="notifications[0].channels[0]", equals="in_app")
- verify: count(subject="$.notifications[0].channels", equals=1)
- fixture: morgan-unregistered-notice — a `report.ready` notification for `morgan`, sent after the phone was removed
- arrange: header(name="authorization", value="Bearer $MORGAN_TOKEN")
- arrange: no_body()
- does:
  - holds 25 entries when the request names no page size
- verify: count(subject="$.notifications", equals=25)
- fixture: crowded-inbox — 101 notifications in `alex`'s inbox
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: no_body()
- does:
  - holds 25 entries for a negative page size, and the token `bzoyNQ` opens the next page at offset 25
- verify: json_path(path="nextPageToken", equals="bzoyNQ")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="page_size", value=-1)
- does:
  - holds 99 entries for a page size of 99, just under the largest page
- verify: count(subject="$.notifications", equals=99)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="page_size", value=99)
- does:
  - holds 100 entries for a page size of 100, the largest page
- verify: count(subject="$.notifications", equals=100)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="page_size", value=100)
- does:
  - holds no more than 100 entries for a page size of 101, so the next page opens at offset 100 with the token `bzoxMDA`
- verify: json_path(path="nextPageToken", equals="bzoxMDA")
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="page_size", value=101)
- does:
  - keeps the body and the ticket id the request carried
- verify: json_path(path="notifications[0].body", equals="QA comment")
- verify: json_path(path="notifications[0].ticketId", equals="TD-1")
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: no_body()
- does:
  - never lists another person's notifications
- verify: grpc_status(code="OK")
- verify: omits(subject="notifications", text="@admin-inbox.last_id")
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: no_body()
- does:
  - lists a notification the person marked read with `read` true, beside the unread ones
- verify: json_path(path="notifications[0].id", equals="@dana-inbox.last_id")
- verify: json_path(path="notifications[0].read", equals=true)
- verify: json_path(path="notifications[1].id", equals="@dana-inbox.second_id")
- verify: json_path(path="notifications[1].read", absent=true)
- fixture: dana-inbox — three notifications for `dana`, the newest marked read
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: no_body()
- request:
  - field: `page_size` (int32, optional) how many entries a page holds. 0 or less means 25, more than 100 means 100
  - field: `page_token` (string, optional) the `next_page_token` of the page before. Empty means the first page
  - notes: metadata `authorization: Bearer <person's token>` is required
- response:
  - field: `notifications` (repeated Notification) the page, newest first
  - field: `next_page_token` (string) the token of the next page, empty on the last one
  - notes: a Notification carries `id`, `recipient_id`, `kind`, `title`, `body`, `ticket_id`, `asset_id`, `channels`, `read` and `created_at`
- status: OK with the caller's newest notification first, the one the dispatcher wrote for the newest event
- verify: grpc_status(code="OK")
- verify: json_path(path="notifications[0].id", equals="@admin-inbox.last_id")
- verify: json_path(path="notifications[0].title", equals="@admin-inbox.last_title")
- verify: json_path(path="notifications[1].id", equals="@admin-inbox.first_id")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: no_body()
- status: INVALID_ARGUMENT when the page token is not one the server issued
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="page_token", value="not-a-token")
- status: INVALID_ARGUMENT when the page token decodes to a negative offset
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- arrange: body(field="page_token", value="bzotMQ")
- auth: PERMISSION_DENIED when a service token calls it, because an inbox belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: no_body()
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: no_body()
- code: `repo://zeta/notifications/server/server.go::ListNotifications` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::List` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::Notifications` @116e6444d507
- code: `repo://zeta/notifications/handlers/dispatch.go::deliver` @d934de1314b6
- code: `repo://zeta/notifications/handlers/providers.go::Send` @990dbb7ebc80
- code: `repo://zeta/notifications/domain/notification.go::NewNotification` @54ac64aa9318
- code: `repo://zeta/notifications/domain/recipients.go::RequestedTargets` @8f62bc86cbca
- code: `repo://zeta/notifications/app/directory.go::Preference` @871c40add175
- code: `repo://zeta/notifications/app/container.go::DispatchRunner` @c3cf3b8ee220
- code: `repo://zeta/notifications/app/seed.go::Seed` @88c33a1364a2
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Paging](../concepts/paging.md)
