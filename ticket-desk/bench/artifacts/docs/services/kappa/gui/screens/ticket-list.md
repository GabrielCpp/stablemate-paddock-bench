---
type: screen
slug: ticket-list
title: My tickets
---
# My tickets

- route: tickets
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer reaches the list
- params:
  - none
- code: `repo://kappa/lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen` @907cc3f3fc0c

The second tab of the [main shell](../../concepts/main-shell.md). It lists every ticket the
customer opened, as [ticket cards](../../concepts/ticket-card.md). The app reads
`GET /v1/tickets` page by page, 50 a page, up to 10 pages, and sorts the result by last update,
newest first. The gateway decides which tickets are the customer's. The app filters nothing.

The sort button reverses the order. Its label names the order a tap would switch to: "Show
oldest first" while the newest ticket is on top, "Show newest first" after a tap. The order
lives for the whole session, so the list keeps it when the customer leaves the tab and comes
back.

The list reloads after the customer files a ticket, sends a reply or reopens a ticket, and when
the [notification poll](../../concepts/notification-polling.md) sees a new notification. A
reload that fails keeps the list it had. With no tickets at all, the screen shows "No tickets
yet" and a second "New ticket" button.

## Components

### list-title

- role: heading
- name: My tickets
- verify: visible(locator="#list-title")
- code: `repo://kappa/lib/core/widgets/widgets.dart` @a5ca9578b973

### new-ticket-button

- role: button
- name: New ticket
- verify: visible(locator="#new-ticket-button")
- code: `repo://kappa/lib/core/widgets/ticket_skeleton.dart::TicketSkeleton` @3ed568d24556
- leads-to: [New ticket](new-ticket.md)

### sort-oldest-first-button

- role: button
- name: Show oldest first
- verify: visible(locator="#sort-oldest-first-button")
- code: `repo://kappa/lib/state/tickets/ticket_list_view_model.dart::TicketListViewModel` @518fc5a75028

### sort-newest-first-button

- role: button
- name: Show newest first
- verify: hidden(locator="#sort-newest-first-button")

The list opens newest first, so the button offering that order shows only after a toggle.

### printer-ticket-card

- fixture: customer-with-ticket — Dana's newest ticket is "Printer jams <stamp>"
- role: button
- name: `Printer jams {stamp}, {status}, {category}`
- verify: visible(locator="#printer-ticket-card")
- code: `repo://kappa/lib/core/widgets/status_chip.dart::StatusChip` @d56ad0c9cfe3
- leads-to: [Ticket](ticket-detail.md)

The card of the newest ticket that a [Customer with a fresh ticket](../../fixtures/customer-with-ticket.md)
filed. The list is newest first, so it is the first card whose label starts "Printer jams".

### ticket-card

- role: button
- name: `{title}, {status}, {category}`
- verify: visible(locator="#ticket-card")
- code: `repo://kappa/lib/core/widgets/ticket_card.dart::TicketCard` @a72953305863
- leads-to: [Ticket](ticket-detail.md)

## Screen states

### loaded

- fixture: signed-in-customer
- shows:
  - [List title](#list-title)
  - [New ticket button](#new-ticket-button)
  - [Sort oldest first button](#sort-oldest-first-button)
- code: `repo://kappa/lib/state/tickets/tickets_store.dart::TicketsStore` @fdb0bfd73223

## Interactions

### toggle-the-sort-order

- on: [Sort oldest first button](#sort-oldest-first-button)
- trigger: click
- role: button
- name: Show oldest first
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - relabels the button to offer the newest-first order back
- verify: visible(locator="#sort-newest-first-button")
- code: `repo://kappa/lib/state/tickets/tickets_store.dart::TicketSortStore` @fdb0bfd73223

### start-a-new-ticket

- on: [New ticket button](#new-ticket-button)
- trigger: click
- role: button
- name: New ticket
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - opens the empty New ticket form
- verify: visible(locator="new-ticket.md#submit-button")
- code: `repo://kappa/lib/core/config/format.dart::formatTimestamp` @81713ced4c07

### open-the-newest-ticket

- on: [Printer ticket card](#printer-ticket-card)
- trigger: click
- role: button
- name: `Printer jams {stamp}, {status}, {category}`
- fixture: customer-with-ticket
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - opens the fresh ticket in Ticket
- verify: visible(locator="ticket-detail.md#ticket-title", text="Printer jams @customer-with-ticket.stamp")

## Passages

### to-a-new-ticket

- from: [Loaded](#loaded)
- steps:
  - [Start a new ticket](#start-a-new-ticket)
- to: [Blank](new-ticket.md#blank)
