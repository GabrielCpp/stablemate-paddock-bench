---
type: concept
slug: main-shell
title: Main shell
---
# Main shell

The main shell is the bottom navigation bar under the five tab screens: [Home](../gui/screens/home.md),
[My tickets](../gui/screens/ticket-list.md), [Help centre](../gui/screens/help.md),
[My devices](../gui/screens/devices.md) and [Inbox](../gui/screens/inbox.md). Each tab keeps
its own navigation stack, so switching tabs and back returns to where the customer was.
Tapping the tab that is already selected returns it to its first screen.

A screen reader reads each tab as its label and its place, such as "Tickets, Tab 2 of 5". The
Inbox tab carries a badge with the unread count from the
[notification poll](notification-polling.md) while that count is above zero.

[New ticket](../gui/screens/new-ticket.md), [Ticket](../gui/screens/ticket-detail.md),
[Article](../gui/screens/article.md), [Report a problem](../gui/screens/report-problem.md) and
[Settings](../gui/screens/settings.md) open over the shell, with Back to return.

A [notification banner](notification-polling.md) can slide in at the top of any screen.
