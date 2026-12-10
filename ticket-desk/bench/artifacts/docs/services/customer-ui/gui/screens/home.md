---
type: screen
slug: home
title: Home
---
# Home

The page a customer lands on after signing in. It greets the customer, counts their open
tickets and unread notifications, lists the open tickets and suggests help articles. Every page
of the app shares the header documented here: the app title, one link per section, the
customer's name and the sign-out button. See [the customer desk](../../concepts/customer-desk.md)
for what the app is for and [Signing in](../../concepts/signing-in.md) for how a session starts.

A ticket counts as open while its status is open, triaged, in progress or pending customer. A
resolved, closed or cancelled ticket leaves the list. Each card shows the assignee's id rather
than a name. Suggested reading holds up to four published articles: the articles the help centre
suggests for the title of the first open ticket, or the four newest published articles when the
customer has no open ticket or nothing matches. With no open ticket, the list says "Nothing is
open. Tell us when something breaks."

The counts read "1 open ticket" and "1 unread notification" for one, and use the plural for any
other number, zero included. The header's Inbox link carries the unread count as a badge, such
as "Inbox 1", and has no badge at zero. A notification that reaches an open page shows its title
in a toast for six seconds, see [Notifications](../../concepts/notifications.md).

- route: /
- requires:
  - a signed-in customer, Casey unless a claim names another fixture
- params:
  - none
- entry: the address the identity provider returns to after sign-in, and the app's root typed by hand
- detail: [The customer desk](../../concepts/customer-desk.md)
- code: `repo://gamma/apps/customer-ui/src/routes/+page.svelte` @dd9287d68913
- code: `repo://gamma/packages/common/src/index.ts` @60c7932f7071
- code: `repo://gamma/packages/common/src/server.ts` @2c9fbea996d7
- code: `repo://gamma/packages/protobuf/src/ticket.ts` @d047d782e396
- code: `repo://gamma/packages/protobuf/src/notifications.ts` @13fafd05f9e4
- code: `repo://gamma/packages/protobuf/src/knowledge.ts` @e2cb57355413
- code: `repo://gamma/packages/protobuf/src/user.ts` @74abfb394da8
- code: `repo://gamma/packages/protobuf/src/audit.ts` @5f0446c2ca9b
- code: `repo://gamma/packages/protobuf/src/reporting.ts` @42ce5112fc61

## Components

### greeting

- role: heading
- name: Hello, Casey Customer
- verify: visible(locator="#greeting", count=1)
- fixture: signed-in-casey
- states: greets the signed-in customer by name, here Casey
  - fixture: signed-in-casey
  - verify: visible(locator="#greeting", text="Hello, Casey Customer")

### count-strip

- selector: div.strip
- role: generic
- name: none
- verify: visible(locator="#count-strip", text="6 open tickets")
- fixture: signed-in-casey
- code: `repo://gamma/apps/customer-ui/src/routes/+page.server.ts::load` @0c8bc6f445e6
- code: `repo://gamma/packages/common/src/domain.ts::activeStatuses` @b5087eb472b9
- code: `repo://gamma/packages/common/src/server/clients.ts::createClients` @32a06f4a0e23
- code: `repo://gamma/packages/protobuf/src/gen/audit/v1/audit_pb.ts::AuditService` @838a8421e46d
- code: `repo://gamma/packages/protobuf/src/gen/reporting/v1/reporting_pb.ts::ReportingService` @8b6f955b178e

### unread-link

- role: link
- name: 0 unread notifications
- verify: visible(locator="#unread-link", count=1)
- fixture: signed-in-casey
- states: shown while the customer has no unread notification
  - fixture: signed-in-casey
  - verify: visible(locator="#unread-link", text="0 unread notifications")
- code: `repo://gamma/apps/customer-ui/src/routes/+layout.server.ts::load` @e44c723aca7a

### unread-link-one

- role: link
- name: 1 unread notification
- verify: visible(locator="#unread-link-one", count=0)
- fixture: signed-in-casey
- states: shown while the customer has exactly one unread notification
  - fixture: one-unread-notification
  - verify: visible(locator="#unread-link-one", text="1 unread notification")
- leads-to: [Inbox](inbox.md)

### open-a-ticket

- role: link
- name: Open a ticket
- verify: visible(locator="#open-a-ticket", text="Open a ticket")
- fixture: signed-in-casey
- leads-to: [New ticket](new-ticket.md)

### open-tickets-heading

- role: heading
- name: Open tickets
- verify: visible(locator="#open-tickets-heading", text="Open tickets")
- fixture: signed-in-casey

### open-ticket-list

- selector: ul.ticket-list
- role: list
- name: none
- verify: visible(locator="#open-ticket-list", count=1)
- fixture: signed-in-casey
- states: lists Casey's open tickets, the triaged VPN ticket among them
  - fixture: signed-in-casey
  - verify: visible(locator="#open-ticket-list", text="TD-3 VPN drops every hour")
- code: `repo://gamma/packages/common/src/components/TicketCard.svelte` @7593cf800af2
- code: `repo://gamma/packages/common/src/components/PriorityChip.svelte` @df1441a4f506
- code: `repo://gamma/packages/common/src/components/StatusBadge.svelte` @1600a069201f
- code: `repo://gamma/packages/common/src/components/ticket_age_label.svelte` @970d3a35fecb

### pending-ticket-card

- role: link
- name: TD-5 Second monitor not detected Normal Pending customer Hardware assigned to alex
- verify: visible(locator="#pending-ticket-card", count=1)
- fixture: signed-in-casey
- states: Casey's pending ticket shows its id, title, priority, status, category and assignee id
  - fixture: signed-in-casey
  - verify: visible(locator="#pending-ticket-card", text="TD-5 Second monitor not detected")

### newest-ticket-card

- role: link
- name: TD-{…}
- verify: visible(locator="#newest-ticket-card", text="TD-")
- fixture: signed-in-casey
- states: the newest open ticket comes first, here the one Dana has just opened
  - fixture: dana-newest-ticket
  - verify: visible(locator="#newest-ticket-card", text="@dana-newest-ticket.title")
- leads-to: [Ticket](ticket.md)

### suggested-reading-heading

- role: heading
- name: Suggested reading
- verify: visible(locator="#suggested-reading-heading", text="Suggested reading")
- fixture: signed-in-casey

### reading-list

- selector: div.grid-cards
- role: generic
- name: none
- verify: visible(locator="#reading-list", text="found this helpful")
- fixture: signed-in-casey
- code: `repo://gamma/packages/common/src/components/ArticleCard.svelte` @5f316dabb109

### toast

- selector: div.toast
- role: status
- name: none
- verify: visible(locator="#toast", count=0)
- fixture: signed-in-casey
- states: shows the title of each notification that reaches the open page
  - fixture: live-notifications
  - verify: visible(locator="#toast", text="Live update")
- code: `repo://gamma/apps/customer-ui/src/routes/api/notifications/stream/+server.ts::GET` @c49ddf270e3c
- code: `repo://gamma/packages/common/src/server/endpoints.ts::relayNotifications` @bf243b4000e6

### document-root

- selector: html
- role: document
- name: none
- verify: attribute(locator="#document-root", name="lang", equals="en")
- fixture: signed-in-casey
- code: `repo://gamma/apps/customer-ui/src/app.html` @260c0040233e

### app-title

- selector: span.app-title
- role: generic
- name: none
- verify: visible(locator="#app-title", text="Ticket Desk")
- fixture: signed-in-casey
- code: `repo://gamma/apps/customer-ui/src/routes/+layout.svelte` @4b2bd3923b78
- code: `repo://gamma/packages/common/src/components/AppHeader.svelte` @f29a13818760
- code: `repo://gamma/packages/common/src/styles.css` @51664973cfb5

### signed-in-name

- selector: span.muted
- role: generic
- name: none
- verify: visible(locator="#signed-in-name", text="Casey Customer")
- fixture: signed-in-casey

### nav-home

- role: link
- name: Home
- verify: attribute(locator="#nav-home", name="aria-current", equals="page")
- fixture: signed-in-casey
- leads-to: [Home](home.md)

### nav-my-tickets

- role: link
- name: My tickets
- verify: visible(locator="#nav-my-tickets", text="My tickets")
- fixture: signed-in-casey
- leads-to: [My tickets](my-tickets.md)

### nav-new-ticket

- role: link
- name: New ticket
- verify: visible(locator="#nav-new-ticket", text="New ticket")
- fixture: signed-in-casey
- leads-to: [New ticket](new-ticket.md)

### nav-help-centre

- role: link
- name: Help centre
- verify: visible(locator="#nav-help-centre", text="Help centre")
- fixture: signed-in-casey
- leads-to: [Help centre](help-centre.md)

### nav-my-devices

- role: link
- name: My devices
- verify: visible(locator="#nav-my-devices", text="My devices")
- fixture: signed-in-casey
- leads-to: [My devices](my-devices.md)

### nav-inbox

- role: link
- name: Inbox
- verify: visible(locator="#nav-inbox", count=1)
- fixture: signed-in-casey
- states: carries no badge while nothing is unread
  - fixture: signed-in-casey
  - verify: visible(locator="#nav-inbox", text="Inbox")

### nav-inbox-with-badge

- role: link
- name: Inbox 1
- verify: visible(locator="#nav-inbox-with-badge", count=0)
- fixture: signed-in-casey
- states: carries the unread count as a badge
  - fixture: one-unread-notification
  - verify: visible(locator="#nav-inbox-with-badge", text="Inbox 1")

### nav-settings

- role: link
- name: Settings
- verify: visible(locator="#nav-settings", text="Settings")
- fixture: signed-in-casey
- leads-to: [Settings](settings.md)

### sign-out-button

- role: button
- name: Sign out
- verify: visible(locator="#sign-out-button", text="Sign out")
- fixture: signed-in-casey

## Interactions

### sign-out

- on: [Sign out button](#sign-out-button)
- trigger: click
- role: button
- name: Sign out
- fixture: signed-in-casey
- keyboard: Tab to focus, Enter to activate
- verify: focusable(locator="#sign-out-button", activates="Enter")
- does:
  - ends the session and sends the browser to the identity provider's sign-in page
- verify: title(equals="Sign in")
- code: `repo://gamma/apps/customer-ui/src/hooks.server.ts::handle` @43411fd48bae
- code: `repo://gamma/apps/customer-ui/src/app.d.ts::Locals` @2665999e6ef8
- code: `repo://gamma/packages/common/src/server/hook.ts::createHandle` @5aba51d62d3b
- code: `repo://gamma/packages/common/src/server/session.ts::SessionManager` @d933c59a3137
- code: `repo://gamma/packages/common/src/server/oidc.ts::createOidcProvider` @03734dd73b55
- code: `repo://gamma/packages/common/src/server/config.ts::loadAuthConfig` @a85a5a2bfefe
- code: `repo://gamma/packages/common/src/server/cookies.ts::sign` @e7da50761ff8
- code: `repo://gamma/packages/common/src/server/store.ts::MemoryStore` @004e06ed2463
- code: `repo://gamma/packages/common/src/app.d.ts::Locals` @f25e48f41d52

### go-to-my-tickets

- on: [Nav my tickets](#nav-my-tickets)
- trigger: click
- role: link
- name: My tickets
- fixture: signed-in-casey
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="#nav-my-tickets", activates="Enter")
- does:
  - opens My tickets with the status filter set to any status
- verify: value(locator="my-tickets.md#status-select", equals="0")

### go-to-my-devices

- on: [Nav my devices](#nav-my-devices)
- trigger: click
- role: link
- name: My devices
- fixture: signed-in-dana
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="#nav-my-devices", activates="Enter")
- does:
  - opens My devices, which lists Dana's three devices
- verify: visible(locator="my-devices.md#device-list", text="ThinkBook 14")

### go-to-help-centre

- on: [Nav help centre](#nav-help-centre)
- trigger: click
- role: link
- name: Help centre
- fixture: signed-in-casey
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="#nav-help-centre", activates="Enter")
- does:
  - opens the help centre with every category chosen
- verify: value(locator="help-centre.md#category-select", equals="")

### go-to-inbox

- on: [Unread link, one](#unread-link-one)
- trigger: click
- role: link
- name: 1 unread notification
- fixture: one-unread-notification
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="#unread-link-one", activates="Enter")
- does:
  - opens the inbox, where the unread notification waits to be marked read
- verify: visible(locator="inbox.md#mark-as-read", count=1)

## Screen states

### loaded

- shows:
  - [Greeting](#greeting)
  - [Open tickets heading](#open-tickets-heading)
  - [Suggested reading heading](#suggested-reading-heading)
  - [Open a ticket](#open-a-ticket)
- fixture: signed-in-casey

### dana-loaded

- shows:
  - [Open tickets heading](#open-tickets-heading)
  - [Open a ticket](#open-a-ticket)
  - [Greeting](#greeting) absent
- fixture: signed-in-dana

### one-unread

- shows:
  - [Unread link, one](#unread-link-one)
  - [Open tickets heading](#open-tickets-heading)
- fixture: one-unread-notification

### caught-up

- shows:
  - [Unread link](#unread-link)
  - [Open tickets heading](#open-tickets-heading)
- fixture: signed-in-casey

## Passages

### to-my-tickets

- from: [Loaded](#loaded)
- steps:
  - [go-to-my-tickets](#go-to-my-tickets)
- to: [Loaded](my-tickets.md#loaded)
- requests:
  - GET /tickets/__data.json

### to-my-devices

- from: [Dana loaded](#dana-loaded)
- steps:
  - [go-to-my-devices](#go-to-my-devices)
- to: [Loaded](my-devices.md#loaded)
- requests:
  - GET /devices/__data.json

### to-help-centre

- from: [Loaded](#loaded)
- steps:
  - [go-to-help-centre](#go-to-help-centre)
- to: [Loaded](help-centre.md#loaded)
- requests:
  - GET /help/__data.json

### to-inbox

- from: [One unread](#one-unread)
- steps:
  - [go-to-inbox](#go-to-inbox)
- to: [Unread](inbox.md#unread)
- requests:
  - GET /inbox/__data.json
