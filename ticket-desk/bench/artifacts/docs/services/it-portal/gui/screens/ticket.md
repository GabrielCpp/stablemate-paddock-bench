---
type: screen
slug: ticket
title: Ticket
---
# Ticket

One ticket, worked by an agent: its description, its two SLA deadlines, the controls to assign,
move and cancel it, the devices and articles linked to it, its watchers, the conversation and
the history of every field that changed. Which moves the **Move to** list offers follows the
[ticket lifecycle](../../concepts/ticket-lifecycle.md). The deadlines are the
[SLA timers](../../concepts/sla-timers.md). Every act posts a form action to this page and the
page reloads its data, so the result shows on the page the act was taken on. The claims below
stand on a [fresh ticket](../../fixtures/portal-ticket.md) each scenario opens for itself.

A link above the title leads back to the queue. The two Link buttons, one for a device and one
for an article, share the accessible name `Link`, and nothing but their position tells them
apart, so this book leaves both link acts and their refusals unchecked. Assigning to another
agent, adding a watcher and mentioning someone pick an agent by the name the seed gave them,
which this book cannot read.

- route: /tickets/:id
- requires:
  - [Fresh ticket](../../fixtures/portal-ticket.md)
- params:
  - `id` — the ticket id
- detail: [Ticket lifecycle](../../concepts/ticket-lifecycle.md)
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.svelte` @fe0efcaa7af3
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts` @8c838ee82ec7
- code: `repo://gamma/apps/it-portal/src/routes/api/attachments/+server.ts` @0ed43bc9726a
- code: `repo://gamma/apps/it-portal/src/routes/+error.svelte` @ffd5cdeb508c

## Components

### ticket-strips

The two strips under the title. The first holds the ticket id, its category, when it was
opened, `Customer <name>`, `Assignee <name or nobody>` and, for an admin, the audit log link.
The second holds the First response and Resolution deadlines.

- selector: div.strip
- role: none
- name: none
- verify: visible(locator="#ticket-strips", text="First response", count=1)
- states: absent on the error page a failed load shows
  - fixture: portal-ticket
  - verify: visible(locator="#ticket-strips", count=2)

### status-badge

- selector: span.badge
- role: none
- name: none
- verify: visible(locator="#status-badge")
- states: absent on the error page a failed load shows
  - fixture: portal-ticket
  - verify: visible(locator="#status-badge", count=1)

### audit-log-link

Shown to an admin only. It opens the [audit log](admin-audit.md) filtered to this ticket.

- role: link
- name: Audit log
- verify: hidden(locator="#audit-log-link")

### work-heading

The section of controls that change the ticket. A closed or cancelled ticket has none.

- role: heading
- name: Work the ticket
- verify: visible(locator="#work-heading")

### assign-to-me

- role: button
- name: Assign to me
- verify: visible(locator="#assign-to-me")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#assign-to-me")

### assign-to

Lists every agent by name, or email when the agent has no name, after `Choose an agent`.

- role: combobox
- name: Assign to
- verify: visible(locator="#assign-to", text="Choose an agent")

### assign-button

- role: button
- name: Assign
- verify: visible(locator="#assign-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#assign-button")

### move-to

Lists `Choose`, then the statuses the ticket may move to next.

- role: combobox
- name: Move to
- verify: value(locator="#move-to", equals="0")

### history-note

- role: textbox
- name: Note for the history
- verify: value(locator="#history-note", equals="")

### move-button

- role: button
- name: Move
- verify: visible(locator="#move-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#move-button")

### cancel-reason

- role: textbox
- name: Reason to cancel
- verify: value(locator="#cancel-reason", equals="")

### cancel-button

- role: button
- name: Cancel ticket
- verify: visible(locator="#cancel-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#cancel-button")

### devices-heading

- role: heading
- name: Devices
- verify: visible(locator="#devices-heading")

### linked-device-card

The card of each linked device: its model, its status, its tag, its kind and its location, with
an Unlink button below. The card opens the [device](asset.md). A ticket with no device says
`No device linked.`

- role: link
- one-per: `asset` — one card per device linked to the ticket
- name: `ThinkPad T14 {asset.details}`
- unique-by: `asset.id` — the device the card opens
- verify: hidden(locator="#linked-device-card")
- leads-to: [Device](asset.md)

### link-device

Lists `Choose`, then each device not yet linked, as its tag and model.

- role: combobox
- name: Link a device
- verify: value(locator="#link-device", equals="")

### articles-heading

- role: heading
- name: Articles
- verify: visible(locator="#articles-heading")

### linked-article-card

The card of each linked article: its title, the opening of its body, its category and how many
readers found it helpful. The card opens the [article](article.md). A ticket with no article
says `No article linked.`

- role: link
- one-per: `article` — one card per article linked to the ticket
- name: `QA article {article.details}`
- unique-by: `article.id` — the article the card opens
- verify: hidden(locator="#linked-article-card")
- leads-to: [Article](article.md)

### link-article

Lists `Choose`, then each published article not yet linked, by title.

- role: combobox
- name: Link an article
- verify: value(locator="#link-article", equals="")

### watchers-heading

- role: heading
- name: Watchers
- verify: visible(locator="#watchers-heading")

### add-watcher

Lists `Choose`, then every agent.

- role: combobox
- name: Add a watcher
- verify: value(locator="#add-watcher", equals="")

### watch-button

- role: button
- name: Watch
- verify: visible(locator="#watch-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#watch-button")

### conversation-heading

- role: heading
- name: Conversation
- verify: visible(locator="#conversation-heading")

### comment-thread

Every comment, oldest first, with its author's name and time. An internal comment carries an
`Internal` chip. A ticket with no comment has no thread.

- selector: ul.comment-thread
- role: none
- name: none
- verify: visible(locator="#comment-thread", count=0)
- keyboard: none, because the thread is read rather than operated
- states: absent until the ticket has a comment
  - fixture: portal-ticket
  - verify: hidden(locator="#comment-thread")

### muted-notes

The grey lines a ticket with nothing linked shows: `No device linked.`, `No article linked.`
and, with no comment yet, `No comments yet.`

- selector: p.muted
- role: none
- name: none
- verify: visible(locator="#muted-notes", text="No comments yet.", count=1)
- states: absent on the error page a failed load shows
  - fixture: portal-ticket
  - verify: visible(locator="#muted-notes", text="No device linked.", count=1)

### no-watchers

- selector: li.muted
- role: none
- name: none
- verify: visible(locator="#no-watchers", text="Nobody is watching.")
- states: absent on the error page a failed load shows
  - fixture: portal-ticket
  - verify: visible(locator="#no-watchers", count=1)

### comment-box

- role: textbox
- name: Comment
- verify: value(locator="#comment-box", equals="")

### mention

Lists `Mention someone`, then every agent. Choosing one appends `@<the part of their email
before the @>` and a space to the comment, after a space when the comment does not end in one.

- role: combobox
- name: Mention
- verify: value(locator="#mention", equals="")

### public-radio

Public is picked when the page opens.

- role: radio
- name: Public
- verify: visible(locator="#public-radio")

### internal-radio

- role: radio
- name: Internal
- verify: visible(locator="#internal-radio")

### attachments-input

Uploads each picked file to `POST /api/attachments` as soon as it is picked, owned by this
ticket, and lists it below by name and size. A refused file shows `<file name>: <reason>`, such
as `Files are limited to 10 MB.` The comment then carries the uploaded files.

- role: button
- name: Attachments
- verify: visible(locator="#attachments-input")

### uploaded-files

- selector: ul.attachment-list
- role: none
- name: none
- verify: visible(locator="#uploaded-files", count=0)
- keyboard: none, because the list is read rather than operated
- states: empty until a file is picked
  - fixture: portal-ticket
  - verify: hidden(locator="#uploaded-files")

### add-comment-button

- role: button
- name: Add comment
- verify: visible(locator="#add-comment-button")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#add-comment-button")

### history-heading

The section under it is a table of every change, with the columns When, Who, Field, From and To.

- role: heading
- name: History
- verify: visible(locator="#history-heading")

### form-error

The refusal a form action returns.

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until a form action refuses
  - fixture: portal-ticket
  - verify: hidden(locator="#form-error")

### form-notice

The confirmation a form action returns.

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#form-notice", count=0)
- keyboard: none, because the notice is read rather than operated
- states: absent until a form action answers
  - fixture: portal-ticket
  - verify: hidden(locator="#form-notice")

### error-page

The page the portal shows when a load fails: the status code as its heading, the reason, and a
link back to the home page.

- selector: main.container
- role: none
- name: none
- verify: visible(locator="#error-page", count=0)
- keyboard: none, because the page is read rather than operated
- states: absent until a load fails
  - fixture: portal-ticket
  - verify: hidden(locator="#error-page")

## Interactions

### open-an-unknown-ticket

- on: [error-page](#error-page)
- trigger: navigate
- role: none
- name: none
- keyboard: none, because the address is typed rather than a control operated
- does: a ticket id the ticket service does not know shows the error page with status 404
  - arrange: visit(path="/tickets/no-such-ticket")
  - verify: visible(locator="#error-page", text="404")
- code: `repo://gamma/apps/it-portal/src/routes/+error.svelte` @ffd5cdeb508c

### open-the-portal-ticket

- on: [work-heading](#work-heading)
- trigger: navigate
- role: heading
- name: Work the ticket
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: none, because the address is typed rather than a control operated
- does: the ticket opens with the strip naming nobody as its assignee
  - verify: visible(locator="#ticket-strips", text="Assignee nobody", count=1)
- does: the badge reads Open
  - verify: visible(locator="#status-badge", text="Open")
- does: an Open ticket may move to Triaged
  - verify: visible(locator="#move-to", text="Triaged")
- does: an Open ticket may not move straight to Resolved
  - verify: visible(locator="#move-to", text="Resolved", count=0)
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::load` @8c838ee82ec7

### assign-to-me-click

- on: [assign-to-me](#assign-to-me)
- trigger: click
- role: button
- name: Assign to me
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#assign-to-me", activates="Enter")
- does: the ticket goes to the signed-in agent and their team and the page says so
  - verify: visible(locator="#form-notice", text="Assigned to you.")
- does: the strip no longer names nobody as the assignee
  - verify: visible(locator="#ticket-strips", text="Assignee nobody", count=0)
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### assign-without-choice

- on: [assign-button](#assign-button)
- trigger: click
- role: button
- name: Assign
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#assign-button", activates="Enter")
- when: the Assign to list still reads Choose an agent
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="Choose who takes the ticket.")
- does: the ticket keeps nobody as its assignee
  - verify: visible(locator="#ticket-strips", text="Assignee nobody", count=1)
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### move-without-choice

- on: [move-button](#move-button)
- trigger: click
- role: button
- name: Move
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#move-button", activates="Enter")
- when: the Move to list still reads Choose
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="Choose the next status.")
- does: the ticket stays Open
  - verify: visible(locator="#status-badge", text="Open")
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### move-to-in-progress

- on: [move-button](#move-button)
- trigger: click
- role: button
- name: Move
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#move-button", activates="Enter")
- when: In progress is chosen and a note is written
  - arrange: select(locator="#move-to", option="In progress")
  - arrange: fill(locator="#history-note", value="Looking into it")
- does: the ticket moves and the page says so
  - verify: visible(locator="#form-notice", text="Status updated.")
- does: the badge reads the new status
  - verify: visible(locator="#status-badge", text="In progress")
- does: the next moves offered are those of an In progress ticket
  - verify: visible(locator="#move-to", text="Pending customer")
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### write-nothing

- on: [add-comment-button](#add-comment-button)
- trigger: click
- role: button
- name: Add comment
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#add-comment-button", activates="Enter")
- when: the comment box holds only spaces
  - arrange: fill(locator="#comment-box", value="   ")
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="Write a comment first.")
- does: the conversation stays empty
  - verify: visible(locator="#muted-notes", text="No comments yet.", count=1)
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### add-an-internal-comment

- on: [add-comment-button](#add-comment-button)
- trigger: click
- role: button
- name: Add comment
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#add-comment-button", activates="Enter")
- when: the comment is written and Internal is picked
  - arrange: fill(locator="#comment-box", value="Checked the cable")
  - arrange: click(locator="#internal-radio")
- does: the comment joins the conversation and the page says so
  - verify: visible(locator="#form-notice", text="Comment added.")
- does: the conversation shows the comment with the Internal chip
  - verify: visible(locator="#comment-thread", text="Internal")
- does: the comment box empties for the next comment
  - verify: value(locator="#comment-box", equals="")
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### watch-without-choice

- on: [watch-button](#watch-button)
- trigger: click
- role: button
- name: Watch
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#watch-button", activates="Enter")
- when: the Add a watcher list still reads Choose
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="Choose who should watch.")
- does: the ticket still has nobody watching
  - verify: visible(locator="#no-watchers", text="Nobody is watching.")
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### cancel-the-ticket

- on: [cancel-button](#cancel-button)
- trigger: click
- role: button
- name: Cancel ticket
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#cancel-button", activates="Enter")
- when: a reason is written
  - arrange: fill(locator="#cancel-reason", value="Raised twice")
- does: the ticket is cancelled and the page says so
  - verify: visible(locator="#form-notice", text="Ticket cancelled.")
- does: the badge reads Cancelled
  - verify: visible(locator="#status-badge", text="Cancelled")
- does: a cancelled ticket offers no controls to work it
  - verify: hidden(locator="#work-heading")
- does: a cancelled ticket takes no more comments
  - verify: hidden(locator="#add-comment-button")
- code: `repo://gamma/apps/it-portal/src/routes/tickets/[id]/+page.server.ts::actions` @8c838ee82ec7

### attach-a-file

- on: [attachments-input](#attachments-input)
- trigger: upload(file="docs/services/it-portal/fixtures/files/cable-photo.txt")
- role: button
- name: Attachments
- fixture: portal-ticket
- arrange: visit(path="/tickets/@portal-ticket.id")
- keyboard: Enter or Space on the focused file input opens the picker
- verify: focusable(locator="#attachments-input")
- does: the file is uploaded for this ticket and listed under the field by its name
  - verify: visible(locator="#uploaded-files", text="cable-photo.txt")
- code: `repo://gamma/apps/it-portal/src/routes/api/attachments/+server.ts::POST` @0ed43bc9726a

## Screen states

### loaded

An open ticket as an agent finds it.

- fixture: portal-ticket
- shows:
  - [work-heading](#work-heading)
  - [assign-to-me](#assign-to-me)
  - [move-button](#move-button)
  - [cancel-button](#cancel-button)
  - [devices-heading](#devices-heading)
  - [articles-heading](#articles-heading)
  - [watchers-heading](#watchers-heading)
  - [conversation-heading](#conversation-heading)
  - [add-comment-button](#add-comment-button)
  - [history-heading](#history-heading)

### cancelled

A cancelled ticket: its record stays readable and nothing on it can be worked.

- fixture: none, because only a walk that cancels its own fresh ticket reaches this look
- shows:
  - [conversation-heading](#conversation-heading)
  - [history-heading](#history-heading)
  - [work-heading](#work-heading) absent
  - [add-comment-button](#add-comment-button) absent
