---
type: screen
slug: queue
title: Queue
---
# Queue

The agent's home page: every ticket the [queue filter](../../concepts/queue-filter.md) selects,
one row each, with the SLA deadline that is closest and a button to take an unassigned ticket.
The page also keeps the agent's [saved views](../../concepts/saved-views.md) in the browser.
Every page of the portal sits inside the shell this page documents: the header with the
navigation, the signed-in user's name and **Sign out**, and the toast that announces a live
notification. Who may open the portal at all is the [access rule](../../concepts/access.md).

The journeys an agent or an admin takes from here:
[save a queue view](../../flows/save-a-queue-view.md),
[take a ticket](../../flows/take-a-ticket.md),
[work a ticket](../../flows/work-a-ticket.md),
[cancel a ticket](../../flows/cancel-a-ticket.md),
[add a device](../../flows/add-a-device.md),
[send a device to repair](../../flows/send-a-device-to-repair.md),
[repair and retire a device](../../flows/repair-and-retire-a-device.md),
[record where a device is](../../flows/move-a-device.md),
[write an article](../../flows/write-an-article.md),
[run the reports](../../flows/run-reports.md),
[try to create a team without a name](../../flows/create-a-team.md),
[schedule a report](../../flows/schedule-a-report.md),
[be refused the admin pages as an agent](../../flows/agent-is-refused-admin.md) and
[review the admin settings](../../flows/review-admin-settings.md).

- route: /
- requires:
  - [Signed-in agent](../../fixtures/portal-agent.md)
- params:
  - `q` — free text; when set, the queue searches instead of listing
  - `status` — repeatable ticket status number, 1 to 7
  - `category` — ticket category number, 1 to 5
  - `priority` — ticket priority number, 1 to 4
  - `assignee` — `me`, `none`, or a user id
  - `team` — a team id
  - `sort` — 1 created, 2 last updated, 3 priority, 4 SLA due
  - `order` — `asc`, anything else is newest first
- detail: [Queue filter](../../concepts/queue-filter.md)
- code: `repo://gamma/apps/it-portal/src/routes/+page.svelte` @402059d861f3
- code: `repo://gamma/apps/it-portal/src/routes/+page.server.ts` @0973a6adea84
- code: `repo://gamma/apps/it-portal/src/lib/queue.ts` @dfe1243ee802
- code: `repo://gamma/apps/it-portal/src/lib/views.ts` @668ca4892a75
- code: `repo://gamma/apps/it-portal/src/routes/+layout.svelte` @b2791fd1472b
- code: `repo://gamma/apps/it-portal/src/routes/+layout.server.ts` @e44c723aca7a
- code: `repo://gamma/apps/it-portal/src/routes/api/notifications/stream/+server.ts` @c49ddf270e3c
- code: `repo://gamma/apps/it-portal/src/hooks.server.ts` @f98e7663abc1

## Components

### fresh-ticket-link

The Title link of a ticket this book opened, whose title starts `QA ticket`. Every Title link
opens its ticket. The queue sorts by last update, newest first, so the
[fresh ticket](../../fixtures/portal-ticket.md) a scenario just opened is the first such link.

- fixture: portal-ticket
- role: link
- one-per: `ticket` — one link per ticket this book opened that the queue lists
- name: `QA ticket {ticket.stamp}`
- unique-by: `ticket.stamp` — the moment the ticket was opened, in its title
- verify: attribute(locator="#fresh-ticket-link", name="href", matches="^/tickets/[^/]+$")
- leads-to: [Ticket](ticket.md)

### app-title

The product name at the left of the header, on every page.

- selector: span.app-title
- role: none
- name: none
- verify: visible(locator="#app-title", text="Ticket Desk IT")

### nav-queue

The header link of the current page carries `aria-current="page"`.

- role: link
- name: Queue
- verify: attribute(locator="#nav-queue", name="aria-current", equals="page")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#nav-queue")
- leads-to: [Queue](queue.md)

### nav-assets

- role: link
- name: Assets
- verify: visible(locator="#nav-assets")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#nav-assets")
- leads-to: [Assets](assets.md)

### nav-knowledge

- role: link
- name: Knowledge
- verify: visible(locator="#nav-knowledge")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#nav-knowledge")
- leads-to: [Knowledge](knowledge.md)

### nav-reports

- role: link
- name: Reports
- verify: visible(locator="#nav-reports")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#nav-reports")
- leads-to: [Reports](reports.md)

### nav-admin

The header shows this link to an admin only, so an agent's header has four links. The admin's
header, with this link, is checked on [Users and roles](admin-users.md).

- role: link
- name: Admin
- verify: hidden(locator="#nav-admin")
- leads-to: [Users and roles](admin-users.md)

### sign-out

- role: button
- name: Sign out
- verify: visible(locator="#sign-out")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#sign-out")

### notification-toast

The shell opens `GET /api/notifications/stream` once per page load. Each notification the
stream delivers replaces the toast's text with its title for six seconds and reloads the
unread count. A navigation clears the toast. A page with no notification shows no toast.

- selector: div.toast
- role: status
- name: none
- verify: visible(locator="#notification-toast", count=0)
- keyboard: none, because the toast is read rather than operated
- states: absent until a notification arrives
  - fixture: portal-agent
  - verify: hidden(locator="#notification-toast")

### queue-heading

- role: heading
- name: Queue
- verify: visible(locator="#queue-heading")
- verify: title(equals="Queue")

### queue-summary

Shown when the ticket service answers the queue summary: `<n> tickets` and
`Oldest open <age>`.

- selector: div.strip
- role: none
- name: none
- verify: visible(locator="#queue-summary", text="Oldest open", count=1)

### search-tickets

- role: searchbox
- name: Search tickets
- verify: visible(locator="#search-tickets")
- keyboard: reachable by Tab, Enter submits the filters
- verify: focusable(locator="#search-tickets")

### status-filter

A multiple-choice list of the seven ticket statuses, none chosen by default.

- role: listbox
- name: Status
- verify: visible(locator="#status-filter", text="Pending customer")

### category-filter

- role: combobox
- name: Category
- verify: value(locator="#category-filter", equals="")

### priority-filter

- role: combobox
- name: Priority
- verify: value(locator="#priority-filter", equals="")

### assignee-filter

Offers Anyone, Me and Unassigned.

- role: combobox
- name: Assignee
- verify: value(locator="#assignee-filter", equals="")

### sort-filter

Offers Last updated, Created, Priority and SLA due. Last updated is the default.

- role: combobox
- name: Sort by
- verify: value(locator="#sort-filter", equals="2")

### order-filter

Offers Newest first and Oldest first. Newest first is the default.

- role: combobox
- name: Order
- verify: value(locator="#order-filter", equals="desc")

### apply-filters

- role: button
- name: Apply
- verify: visible(locator="#apply-filters")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#apply-filters")

### clear-filters

- role: link
- name: Clear
- verify: visible(locator="#clear-filters")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#clear-filters")

### view-name

- role: textbox
- name: View name
- verify: value(locator="#view-name", equals="")

### save-view

- role: button
- name: Save view
- verify: visible(locator="#save-view")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#save-view")

### saved-views-row

The row headed `Saved views`: one link per saved view, each with a Remove button, then the
name box and Save view. While the browser keeps no view the row says `None yet.`

- selector: div.row-tight
- role: none
- name: none
- verify: visible(locator="#saved-views-row", text="None yet.")

### saved-view-link

The link of the view this book saves, `Critical only`. Each saved view gets one such link,
named after the view, which opens the queue with the query the view saved.

- role: link
- name: Critical only
- verify: hidden(locator="#saved-view-link")
- leads-to: [Queue](queue.md)

### remove-view

The Remove button beside the view named Critical only. Each saved view's button is named
`Remove <view name>`.

- role: button
- name: Remove Critical only
- verify: hidden(locator="#remove-view")

### filter-this-page

Narrows the rows already loaded to those whose ticket id, title, status, priority, assignee or
age contains the typed text, ignoring case. It sends no request.

- role: searchbox
- name: Filter this page
- verify: value(locator="#filter-this-page", equals="")

### queue-table

Columns Ticket, Title, Status, Priority, SLA, Assignee and Age, at most 100 rows. Each title
is a link to its ticket. The Assignee column names the holder, or offers Take it when nobody
holds the ticket.

- selector: table.data
- role: none
- name: none
- verify: visible(locator="#queue-table", text="Assignee")
- states: absent while the filter selects no ticket
  - fixture: portal-agent
  - verify: visible(locator="#queue-table", count=1)

### title-column

- role: columnheader
- name: Title
- verify: visible(locator="#title-column")

### take-it

Shown in the Assignee column of each ticket nobody holds. Every such button reads `Take it`
and names no ticket, so a screen reader user meets a column of identical buttons. The book
finds the one it wants by first searching the queue down to that ticket.

- fixture: portal-ticket
- role: button
- name: Take it
- verify: attribute(locator="#take-it", name="type", equals="submit")

### queue-empty

The line the table shows when the filter selects nothing.

- selector: p.muted
- role: none
- name: none
- verify: visible(locator="#queue-empty", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until the filter selects no ticket
  - fixture: portal-agent
  - verify: hidden(locator="#queue-empty")

### form-notice

The confirmation a form action returns.

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#form-notice", count=0)
- keyboard: none, because the notice is read rather than operated
- states: absent until a form action answers
  - fixture: portal-agent
  - verify: hidden(locator="#form-notice")

## Interactions

### search-for-nothing

- on: [apply-filters](#apply-filters)
- trigger: click
- role: button
- name: Apply
- keyboard: Enter in the search box submits the filters
- verify: focusable(locator="#apply-filters", activates="Enter")
- when: the search box holds text no ticket carries
  - arrange: fill(locator="#search-tickets", value="zz-no-ticket-has-this-title")
- does: the queue searches by the text and says it is empty
  - verify: visible(locator="#queue-empty", text="The queue is empty.")
- does: the search text stays in the box after the reload
  - verify: value(locator="#search-tickets", equals="zz-no-ticket-has-this-title")
- code: `repo://gamma/apps/it-portal/src/routes/+page.server.ts::load` @0973a6adea84

### apply-priority-filter

- on: [apply-filters](#apply-filters)
- trigger: click
- role: button
- name: Apply
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#apply-filters", activates="Enter")
- when: Critical, Priority and Oldest first are chosen
  - arrange: select(locator="#priority-filter", option="Critical")
  - arrange: select(locator="#sort-filter", option="Priority")
  - arrange: select(locator="#order-filter", option="Oldest first")
- does: the filters land in the address, one parameter per control
  - verify: url(equals="/?q=&category=&priority=4&assignee=&sort=3&order=asc")
- does: the reloaded page keeps the chosen priority selected
  - verify: value(locator="#priority-filter", equals="4")
- code: `repo://gamma/apps/it-portal/src/lib/queue.ts::parseQueueFilter` @dfe1243ee802

### clear-the-filters

- on: [clear-filters](#clear-filters)
- trigger: click
- role: link
- name: Clear
- keyboard: Enter on the focused link
- verify: focusable(locator="#clear-filters", activates="Enter")
- when: the queue is filtered
  - arrange: visit(path="/?priority=4&order=asc")
- does: the queue reopens at `/` with every filter back at its default
  - verify: url(equals="/")
- does: the priority list reads Any priority again
  - verify: value(locator="#priority-filter", equals="")
- code: `repo://gamma/apps/it-portal/src/routes/+page.svelte` @402059d861f3

### unknown-filter-values

- on: [queue-heading](#queue-heading)
- trigger: navigate
- role: heading
- name: Queue
- keyboard: none, because the address is typed rather than a control operated
- when: the address carries values one past the known ones
  - arrange: visit(path="/?priority=5&sort=5&order=up")
- does: priority 5, one past the highest, falls back to any priority
  - verify: value(locator="#priority-filter", equals="")
- does: sort 5, one past the last, falls back to Last updated
  - verify: value(locator="#sort-filter", equals="2")
- does: an order other than `asc` reads as newest first
  - verify: value(locator="#order-filter", equals="desc")
- code: `repo://gamma/apps/it-portal/src/lib/queue.ts::parseQueueFilter` @dfe1243ee802

### known-filter-values

- on: [queue-heading](#queue-heading)
- trigger: navigate
- role: heading
- name: Queue
- keyboard: none, because the address is typed rather than a control operated
- when: the address carries the last known values
  - arrange: visit(path="/?priority=4&sort=4&order=asc")
- does: priority 4, the highest, is kept
  - verify: value(locator="#priority-filter", equals="4")
- does: sort 4, the last, is kept
  - verify: value(locator="#sort-filter", equals="4")
- does: `order=asc` reads as oldest first
  - verify: value(locator="#order-filter", equals="asc")
- code: `repo://gamma/apps/it-portal/src/lib/queue.ts::parseQueueFilter` @dfe1243ee802

### save-a-view

- on: [save-view](#save-view)
- trigger: click
- role: button
- name: Save view
- keyboard: Enter in the View name box saves the view
- verify: focusable(locator="#save-view", activates="Enter")
- when: the View name box holds a name
  - arrange: visit(path="/?priority=4")
  - arrange: fill(locator="#view-name", value="Critical only")
- does: a link named after the view appears in the saved-views row
  - verify: visible(locator="#saved-view-link")
- does: the name box empties for the next view
  - verify: value(locator="#view-name", equals="")
- does: the browser keeps the views under `portal_views` as a JSON array of name and query
  - verify: stored(key="portal_views", text="[{\"name\":\"Critical only\",\"query\":\"priority=4\"}]")
- code: `repo://gamma/apps/it-portal/src/lib/views.ts::addView` @668ca4892a75

### save-a-blank-view

- on: [save-view](#save-view)
- trigger: click
- role: button
- name: Save view
- keyboard: Enter in the View name box saves the view
- verify: focusable(locator="#save-view", activates="Enter")
- when: the View name box holds only spaces
  - arrange: fill(locator="#view-name", value="   ")
- extends: [save-a-view](#save-a-view)
- does: nothing is saved and the row still says None yet.
  - verify: visible(locator="#saved-views-row", text="None yet.")
- code: `repo://gamma/apps/it-portal/src/routes/+page.svelte` @402059d861f3

### remove-a-view

- on: [remove-view](#remove-view)
- trigger: click
- role: button
- name: Remove Critical only
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#remove-view", activates="Enter")
- when: the browser keeps a view named Critical only
  - arrange: visit(path="/?priority=4")
  - arrange: fill(locator="#view-name", value="Critical only")
  - arrange: click(locator="#save-view")
- does: the view's link leaves the row and the row says None yet. again
  - verify: visible(locator="#saved-views-row", text="None yet.")
- does: the browser keeps an empty list
  - verify: stored(key="portal_views", text="[]")
- code: `repo://gamma/apps/it-portal/src/lib/views.ts::removeView` @668ca4892a75

### take-a-ticket

- on: [take-it](#take-it)
- trigger: click
- role: button
- name: Take it
- fixture: portal-ticket
- arrange: fill(locator="#filter-this-page", value="@portal-ticket.stamp")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#take-it", activates="Enter")
- when: the loaded rows are filtered down to the fresh ticket by the stamp in its title, and nobody holds it
- does: the portal assigns the ticket to the signed-in agent and says so
  - verify: visible(locator="#form-notice", text="Assigned to you.")
- does: the row's Assignee column names the agent instead of offering the button
  - verify: hidden(locator="#take-it")
- code: `repo://gamma/apps/it-portal/src/routes/+page.server.ts::actions` @0973a6adea84

### go-to-assets

- on: [nav-assets](#nav-assets)
- trigger: click
- role: link
- name: Assets
- keyboard: Enter on the focused link
- verify: focusable(locator="#nav-assets", activates="Enter")
- does: the Assets page opens
  - verify: visible(locator="assets.md#assets-heading")
- code: `repo://gamma/apps/it-portal/src/routes/+layout.svelte` @b2791fd1472b

### go-to-knowledge

- on: [nav-knowledge](#nav-knowledge)
- trigger: click
- role: link
- name: Knowledge
- keyboard: Enter on the focused link
- verify: focusable(locator="#nav-knowledge", activates="Enter")
- does: the Knowledge page opens
  - verify: visible(locator="knowledge.md#knowledge-heading")
- code: `repo://gamma/apps/it-portal/src/routes/+layout.svelte` @b2791fd1472b

### go-to-reports

- on: [nav-reports](#nav-reports)
- trigger: click
- role: link
- name: Reports
- keyboard: Enter on the focused link
- verify: focusable(locator="#nav-reports", activates="Enter")
- does: the Reports page opens
  - verify: visible(locator="reports.md#reports-heading")
- code: `repo://gamma/apps/it-portal/src/routes/+layout.svelte` @b2791fd1472b

### sign-out-click

- on: [sign-out](#sign-out)
- trigger: click
- role: button
- name: Sign out
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#sign-out", activates="Enter")
- does: the portal drops the session and sends the browser to the identity provider to sign in again, with the portal's own callback
  - verify: url(matches="redirect_uri=http%3A%2F%2Flocalhost%3A5374%2Fauth%2Fcallback")
- code: `repo://gamma/apps/it-portal/src/hooks.server.ts::handle` @f98e7663abc1

## Screen states

### loaded

The queue as an agent finds it: the heading, the filters, the saved views and the table.

- fixture: portal-agent
- shows:
  - [queue-heading](#queue-heading)
  - [search-tickets](#search-tickets)
  - [apply-filters](#apply-filters)
  - [save-view](#save-view)
  - [nav-assets](#nav-assets)
  - [nav-admin](#nav-admin) absent

## Passages

### open-knowledge

- from: [loaded](#loaded)
- steps:
  - [go-to-knowledge](#go-to-knowledge)
- to: [loaded](knowledge.md#loaded)
- requests:
  - GET /knowledge/__data.json

### open-reports

- from: [loaded](#loaded)
- steps:
  - [go-to-reports](#go-to-reports)
- to: [loaded](reports.md#loaded)
- requests:
  - GET /reports/__data.json
