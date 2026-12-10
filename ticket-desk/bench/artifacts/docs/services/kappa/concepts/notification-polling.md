---
type: concept
slug: notification-polling
title: Notification polling
---
# Notification polling

The app has no platform push. While it is signed in and in the foreground, it reads
`GET /v1/notifications?page_size=20` when it comes to the foreground and every 30 seconds after.
Going to the background stops the polling. The first poll registers the device once with
`POST /v1/devices`, platform `android`, a random `poll-` push token and app version `1.0.0`.

The first answer sets a baseline and shows nothing. A later answer counts a notification as new
when it is unread, was never seen in an earlier answer and is newer than the newest one seen so
far. Each answer's unread count drives the badge on the Inbox tab of the
[main shell](main-shell.md).

Each new notification queues a banner at the top of the screen, oldest first. A banner reads
"<title>: <body>", or the title alone when the body is empty, and a screen reader announces it.
It stays for 5 seconds unless the customer taps its "Dismiss" button. A tap on the banner
itself dismisses it and opens the [Ticket](../gui/screens/ticket-detail.md) it is about.

A new notification also reloads [Home](../gui/screens/home.md),
[My tickets](../gui/screens/ticket-list.md) and [Inbox](../gui/screens/inbox.md), and reloads an
open [Ticket](../gui/screens/ticket-detail.md) when a notification names that ticket. So a reply
from support can take up to 30 seconds to show.

Notifications come from support's side of the stack. The walk cannot write one, so banners and
the badge stay unchecked.
