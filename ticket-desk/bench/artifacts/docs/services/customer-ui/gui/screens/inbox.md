---
type: screen
slug: inbox
title: Inbox
---
# Inbox

The customer's notifications, newest first, up to one hundred. Each shows its title, when it was
sent and its text. A notification about a ticket links to it with "Open ticket". An unread one
has a "Mark as read" button, and a read one is greyed. "Mark all as read" marks every one read.
After either act, the page reloads the list and the header's unread count. With no notification
at all, the list says "Nothing here yet."

The header's Inbox link carries the unread count as a badge, such as "Inbox 1", and shows no
badge at zero. The count comes from the notifications service on every page, and a failure
there shows zero rather than an error.

- route: /inbox
- requires:
  - [One unread notification](../../fixtures/one-unread-notification.md)
- params:
  - none
- detail: [Notifications](../../concepts/notifications.md)
- code: `repo://gamma/apps/customer-ui/src/routes/inbox/+page.svelte` @0ca072337b7b

## Components

### inbox-heading

- role: heading
- name: Inbox
- verify: visible(locator="#inbox-heading", text="Inbox")

### mark-all-as-read

- role: button
- name: Mark all as read
- verify: visible(locator="#mark-all-as-read", text="Mark all as read")

### mark-as-read

- role: button
- name: Mark as read
- verify: visible(locator="#mark-as-read", text="Mark as read")
- fixture: one-unread-notification
- states: one per unread notification
  - fixture: one-unread-notification
  - verify: visible(locator="#mark-as-read", count=1)

### notification

- selector: ul.ticket-list
- role: list
- name: none
- verify: visible(locator="#notification", text="@one-unread-notification.title")
- fixture: one-unread-notification
- states: shows the text the notification carries
  - fixture: one-unread-notification
  - verify: visible(locator="#notification", text="Sent by the book fixture.")
- code: `repo://gamma/apps/customer-ui/src/routes/inbox/+page.server.ts::load` @d631ae40b77b
- code: `repo://gamma/packages/protobuf/src/gen/notifications/v1/notifications_pb.ts::NotificationsService` @43aafc862779
- code: `repo://gamma/packages/common/src/format.ts::formatDateTime` @e5ea201ebcf0

### inbox-link-with-badge

- role: link
- name: Inbox 1
- verify: visible(locator="#inbox-link-with-badge", count=1)
- fixture: one-unread-notification
- states: the header's link carries the one unread notification as a badge
  - fixture: one-unread-notification
  - verify: visible(locator="#inbox-link-with-badge", text="Inbox 1")

### inbox-link

- role: link
- name: Inbox
- verify: visible(locator="#inbox-link", count=0)
- fixture: one-unread-notification
- states: the header's link has no badge only while nothing is unread
  - fixture: one-unread-notification
  - verify: hidden(locator="#inbox-link")

### notice

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#notice", count=0)
- states: shown only after an act the server accepted
  - verify: hidden(locator="#notice")
- code: `repo://gamma/packages/common/src/components/FormMessage.svelte` @d3816c87cf84

## Interactions

### mark-one-read

- on: [Mark as read](#mark-as-read)
- trigger: click
- role: button
- name: Mark as read
- fixture: one-unread-notification
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#mark-as-read")
- does:
  - confirms with "Marked as read."
- verify: visible(locator="#notice", text="Marked as read.")
- does:
  - the notification loses its button, so none is left
- verify: visible(locator="#mark-as-read", count=0)
- does:
  - the header's badge goes with the last unread notification
- verify: visible(locator="#inbox-link", text="Inbox")
- verify: visible(locator="#inbox-link-with-badge", count=0)

### mark-everything-read

- on: [Mark all as read](#mark-all-as-read)
- trigger: click
- role: button
- name: Mark all as read
- fixture: one-unread-notification
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#mark-all-as-read")
- does:
  - confirms with "Everything is marked as read."
- verify: visible(locator="#notice", text="Everything is marked as read.")
- does:
  - no notification keeps a "Mark as read" button
- verify: visible(locator="#mark-as-read", count=0)

### go-home

- on: [Nav home](home.md#nav-home)
- trigger: click
- role: link
- name: Home
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="home.md#nav-home", activates="Enter")
- does:
  - opens Home
- verify: visible(locator="home.md#open-tickets-heading", text="Open tickets")

## Screen states

### unread

- shows:
  - [Inbox heading](#inbox-heading)
  - [Mark as read](#mark-as-read)
  - [Inbox link with badge](#inbox-link-with-badge)
- fixture: one-unread-notification

### all-read

- shows:
  - [Inbox heading](#inbox-heading)
  - [Mark as read](#mark-as-read) absent
  - [Inbox link](#inbox-link)
- fixture: one-unread-notification

## Passages

### mark-the-notification-read

- from: [Unread](#unread)
- steps:
  - [mark-one-read](#mark-one-read)
- to: [All read](#all-read)
- requests:
  - POST /inbox
  - GET /inbox/__data.json

### back-home

- from: [All read](#all-read)
- steps:
  - [go-home](#go-home)
- to: [Caught up](home.md#caught-up)
- requests:
  - GET /__data.json
