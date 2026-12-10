---
type: screen
slug: my-tickets
title: My tickets
---
# My tickets

Every ticket the customer opened, whatever its status, newest activity first. The page asks the
ticket service for the customer's hundred most recent tickets and filters and sorts those, so a
customer with more than a hundred tickets never sees the oldest ones here or on Home. A status filter
narrows the list. A "New ticket" button beside the heading opens [New ticket](new-ticket.md),
like the header's link of the same name. Each card shows the ticket id and title, its priority and status, its
category and the name of the agent it is assigned to, or "unassigned". A card opens the
[ticket](ticket.md).

The filter is a plain GET form, so the chosen status lives in the address as `?status=<n>`,
with the numbers of [the ticket status](../../concepts/ticket-status.md). A value that names no
status, or none at all, shows every ticket.

- route: /tickets
- requires:
  - [Signed-in Casey](../../fixtures/signed-in-casey.md)
- params:
  - status — optional ticket status number, 1 to 7; any other value shows every status
- detail: [Ticket status](../../concepts/ticket-status.md)
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/+page.svelte` @d4d4661bf1f8

## Components

### my-tickets-heading

- role: heading
- name: My tickets
- verify: visible(locator="#my-tickets-heading", text="My tickets")

### new-ticket-button

- selector: a.btn-primary
- role: generic
- name: none
- verify: visible(locator="#new-ticket-button", text="New ticket")

### status-select

- role: combobox
- name: Status
- verify: value(locator="#status-select", equals="0")
- code: `repo://gamma/packages/common/src/components/SelectField.svelte` @5feaa3e7aef0
- code: `repo://gamma/packages/common/src/domain.ts::statusLabels` @b5087eb472b9

### filter-button

- role: button
- name: Filter
- verify: visible(locator="#filter-button", text="Filter")

### ticket-list

- selector: ul.ticket-list
- role: list
- name: none
- verify: visible(locator="#ticket-list", count=1)
- states: lists every ticket that passes the filter, Casey's triaged VPN ticket among them
  - fixture: signed-in-casey
  - verify: visible(locator="#ticket-list", text="TD-3 VPN drops every hour")
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/+page.server.ts::load` @27e32a160db7
- code: `repo://gamma/packages/protobuf/src/gen/ticket/v1/ticket_pb.ts::TicketService` @968a2180ecbc

### pending-ticket-card

- role: link
- name: TD-5 Second monitor not detected Normal Pending customer Hardware assigned to Alex Agent
- verify: visible(locator="#pending-ticket-card", count=1)
- states: shown while the filter lets pending tickets through, with the agent named in full
  - fixture: signed-in-casey
  - verify: visible(locator="#pending-ticket-card", text="assigned to Alex Agent")
- code: `repo://gamma/packages/common/src/server/names.ts::resolveNames` @036c628920f9

### no-match

- selector: p.muted
- role: paragraph
- name: none
- verify: visible(locator="#no-match", count=0)
- states: absent while some ticket passes the filter
  - fixture: signed-in-casey
  - verify: hidden(locator="#no-match")

## Interactions

### filter-by-status

- on: [Filter button](#filter-button)
- trigger: click
- role: button
- name: Filter
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#filter-button", activates="Enter")
- when: Triaged is chosen in the status select
  - arrange: select(locator="#status-select", option="Triaged")
- does:
  - the address takes the status number and the list keeps only Casey's one triaged ticket
- verify: url(equals="/tickets?status=2")
- verify: visible(locator="#ticket-list", text="TD-3 VPN drops every hour")
- verify: hidden(locator="#pending-ticket-card")

### filter-with-no-match

- on: [Filter button](#filter-button)
- trigger: click
- role: button
- name: Filter
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#filter-button")
- when: Cancelled is chosen, a status none of Casey's tickets has
  - arrange: select(locator="#status-select", option="Cancelled")
- extends: [filter-by-status](#filter-by-status)
- does:
  - the list is replaced by the message "No tickets match."
- verify: visible(locator="#no-match", text="No tickets match.")

### open-last-valid-status

- on: [Status select](#status-select)
- trigger: navigate
- role: combobox
- name: Status
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets?status=7")
- does:
  - status 7, the last valid one, selects Cancelled
- verify: value(locator="#status-select", equals="7")
- verify: hidden(locator="#pending-ticket-card")

### open-unknown-status

- on: [Status select](#status-select)
- trigger: navigate
- role: combobox
- name: Status
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets?status=8")
- does:
  - status 8, one past the last valid one, falls back to any status and lists every ticket
- verify: value(locator="#status-select", equals="0")
- verify: visible(locator="#pending-ticket-card", text="TD-5 Second monitor not detected")

## Screen states

### loaded

- shows:
  - [My tickets heading](#my-tickets-heading)
  - [Status select](#status-select)
  - [Filter button](#filter-button)
- fixture: signed-in-casey

## Passages

### filter

- from: [Loaded](#loaded)
- steps:
  - [filter-by-status](#filter-by-status)
- to: [Loaded](#loaded)
- requests:
  - GET /tickets/__data.json
