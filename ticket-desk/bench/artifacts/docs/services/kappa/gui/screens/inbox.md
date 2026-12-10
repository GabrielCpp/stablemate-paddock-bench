---
type: screen
slug: inbox
title: Inbox
---
# Inbox

- route: inbox
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer has an inbox
- params:
  - none
- code: `repo://kappa/lib/features/inbox/screens/inbox_screen.dart::InboxScreen` @512f28ea2592

The fifth tab of the [main shell](../../concepts/main-shell.md). It lists the notifications
`GET /v1/notifications` returns, 50 at most, newest first. An unread one shows a filled bell
and a bold title. Each row shows the title, the body and the time. A tap on an unread row sends
`POST /v1/notifications:read` with its id and reloads the list. A row about a ticket then opens
[Ticket](ticket-detail.md). The reply's unread count also sets the badge on the Inbox tab.

The sort button flips the order between newest first and oldest first, the same way the one on
[My tickets](ticket-list.md) does, but the order resets when the screen is rebuilt. While
anything is unread, a "Mark all read" button sends `POST /v1/notifications:readAll` and
reloads. The [notification poll](../../concepts/notification-polling.md) reloads the list when
a new notification arrives.

Notifications come from support's side of the stack: an agent's reply, a status change, an
assignment. The seed gives Dana none, and the walk cannot write one as support, so the rows,
the badge and "Mark all read" stay unchecked. The checks below cover the empty inbox.

## Components

### inbox-title

- role: heading
- name: Inbox
- verify: visible(locator="#inbox-title")

### caught-up-note

- role: status
- name: You are all caught up.
- verify: visible(locator="#caught-up-note")

### mark-all-read-button

- role: button
- name: Mark all read
- verify: hidden(locator="#mark-all-read-button")

The button shows only while something is unread, and Dana holds nothing unread.

## Screen states

### empty

- fixture: signed-in-customer
- shows:
  - [Inbox title](#inbox-title)
  - [Caught up note](#caught-up-note)
  - [Mark all read button](#mark-all-read-button) absent
- code: `repo://kappa/lib/state/inbox/inbox_view_model.dart::InboxViewModel` @6a5121bbf2de
