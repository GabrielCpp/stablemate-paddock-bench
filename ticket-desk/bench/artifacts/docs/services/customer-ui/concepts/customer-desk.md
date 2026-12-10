---
type: concept
slug: customer-desk
title: The customer desk
---
# The customer desk

`customer-ui` is the web app through which the customers of the IT support desk get help. A
customer opens a ticket when something breaks, follows it as agents work on it, answers the
agent's questions, reopens it when the fix did not hold, looks for an answer in the help centre
first, sees the devices assigned to them, and reads and tunes the notifications the desk sends.
Agents and admins work in a separate app, the agent portal. An agent's act, such as a reply or a
resolution, reaches the customer here.

The browser talks only to this app's own server. That server [signs the customer in](signing-in.md)
and calls the desk's backend services for every page, so no page of the app works without them.
Every page loads its data on the server and arrives complete, and every form is a server
action that confirms in a line under the page heading: a notice for a success, an alert for a
refusal. A backend refusal shows its own message there, and a backend failure while a page loads
shows the error page with the matching status code.

## Journeys

- [Open a ticket](../flows/open-a-ticket.md)
- [Report a device problem](../flows/report-a-device-problem.md)
- [Reply to an agent](../flows/reply-to-an-agent.md)
- [Reopen a resolved ticket](../flows/reopen-a-resolved-ticket.md)
- [Filter my tickets](../flows/filter-my-tickets.md)
- [Find a help article](../flows/find-a-help-article.md)
- [Rate an article](../flows/rate-an-article.md)
- [Read a notification](../flows/read-a-notification.md)
- [Change the time zone](../flows/change-time-zone.md)
- [Follow a stale link](../flows/follow-a-stale-link.md)

## Screens

- [Home](../gui/screens/home.md)
- [My tickets](../gui/screens/my-tickets.md)
- [New ticket](../gui/screens/new-ticket.md)
- [Ticket](../gui/screens/ticket.md)
- [Help centre](../gui/screens/help-centre.md)
- [Article](../gui/screens/article.md)
- [My devices](../gui/screens/my-devices.md)
- [Inbox](../gui/screens/inbox.md)
- [Settings](../gui/screens/settings.md)
- [Unknown ticket](../gui/screens/unknown-ticket.md) and [Unknown article](../gui/screens/unknown-article.md), the error page

## Running it

[The local stack](../ops/customer-ui-local.md) builds the app and serves it on
`http://127.0.0.1:15173`, beside a private copy of the backend. The seeded customers are Casey
Customer (`casey@example.com`) and Dana Customer (`dana@example.com`). The concepts the screens
share are [ticket status](ticket-status.md), [service-level deadlines](sla-deadlines.md),
[attachments](attachments.md) and [notifications](notifications.md).

## Fixtures

The scenarios sign in as a seeded customer and change only what they create:

- [Signed-in Casey](../fixtures/signed-in-casey.md), read only
- [Signed-in Dana](../fixtures/signed-in-dana.md)
- [Fresh ticket title](../fixtures/fresh-ticket-title.md)
- [Dana's newest ticket](../fixtures/dana-newest-ticket.md)
- [Replied ticket](../fixtures/replied-ticket.md) and [Dana's ticket to answer](../fixtures/dana-ticket-to-answer.md)
- [Dana's resolved ticket](../fixtures/dana-resolved-ticket.md) and [Dana's ticket to reopen](../fixtures/dana-ticket-to-reopen.md)
- [Fresh article](../fixtures/fresh-article.md) and [Dana's article to rate](../fixtures/dana-article-to-rate.md)
- [One unread notification](../fixtures/one-unread-notification.md)
- [Live notifications](../fixtures/live-notifications.md)
- [Other time zone](../fixtures/other-time-zone.md)
