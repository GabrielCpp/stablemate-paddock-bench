---
type: rpc
slug: list-unread
title: list-unread
---
# list-unread

A signed-in person reads a page of the notifications they have not read yet, newest first, and
how many unread ones they have in all. The server reads every
[notification](../concepts/notification.md) stored under the caller's login, keeps the unread
ones, counts them, and cuts one page from them as [paging](../concepts/paging.md) explains. The
count covers every unread notification, not only the page. A badge on a phone reads it.

- server: [Notifications service](notifications-service.md)
- name: notifications.v1.NotificationsService/ListUnread
- streaming: unary
- fixture: dana-inbox — three notifications for `dana`, the newest marked read
- does:
  - counts every unread notification in `unread_count`, so a page of size 1 still counts at least the two unread ones the fixture left
- verify: count(subject="$.notifications", equals=1)
- verify: json_path(path="notifications[0].id", equals="@dana-inbox.second_id")
- verify: json_path(path="unreadCount", matches="^([2-9]|[1-9][0-9]+)$")
- verify: json_path(path="nextPageToken", equals="bzox")
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: body(field="page_size", value=1)
- does:
  - the token `bzox` with a page size of 1 answers the second newest unread notification
- verify: count(subject="$.notifications", equals=1)
- verify: json_path(path="notifications[0].id", equals="@dana-inbox.first_id")
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: body(field="page_size", value=1)
- arrange: body(field="page_token", value="bzox")
- request:
  - field: `page_size` (int32, optional) how many entries a page holds. 0 or less means 25, more than 100 means 100
  - field: `page_token` (string, optional) the `next_page_token` of the page before
  - notes: metadata `authorization: Bearer <person's token>` is required
- response:
  - field: `notifications` (repeated Notification) the page of unread notifications, newest first
  - field: `next_page_token` (string) the token of the next page, empty on the last one
  - field: `unread_count` (int32) how many unread notifications the caller has in all
- status: OK with the unread notifications alone, newest first, leaving out the newest one `dana` read
- verify: grpc_status(code="OK")
- verify: json_path(path="notifications[0].id", equals="@dana-inbox.second_id")
- verify: json_path(path="notifications[1].id", equals="@dana-inbox.first_id")
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: no_body()
- status: INVALID_ARGUMENT when the page token is not one the server issued
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: header(name="authorization", value="Bearer $DANA_TOKEN")
- arrange: body(field="page_token", value="not-a-token")
- auth: PERMISSION_DENIED when a service token calls it, because an inbox belongs to a signed-in person
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: header(name="authorization", value="Bearer $SERVICE_TOKEN")
- arrange: no_body()
- auth: UNAUTHENTICATED when the call carries no bearer token
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: no_body()
- code: `repo://zeta/notifications/server/server.go::ListUnread` @71cc8b4343a4
- code: `repo://zeta/notifications/service/service.go::List` @e5e2d700183f
- code: `repo://zeta/notifications/store/store.go::Notifications` @116e6444d507
- contract: `repo://zeta/proto/notifications/v1/notifications.proto`
- detail: [Paging](../concepts/paging.md)
