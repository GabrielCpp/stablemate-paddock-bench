---
type: screen
slug: ticket
title: Ticket
---
# Ticket

One of the customer's tickets: its title, status and priority, its id, category, opening time
and assignee, its two service-level deadlines, its description, its files and its public
conversation. The customer replies here, and reopens the ticket once an agent has resolved it.
See [Ticket status](../../concepts/ticket-status.md) for which statuses allow which act, and
[Service-level deadlines](../../concepts/sla-deadlines.md) for the deadline chips. The page's
title in the browser is the ticket's title.

The rules the page applies:

- The reply form shows on every ticket that is not closed or cancelled.
- "Reopen this ticket" shows only on a resolved ticket.
- A reply made only of spaces is refused with "Write a reply first." The browser itself refuses
  an empty reply, because the field is required.
- After a reply is sent, the field and the reply's file list are emptied.
- A comment the customer wrote is marked as their own. An internal agent note never reaches this
  page.
- An id that names no ticket of the customer's shows [the error page](unknown-ticket.md) with the
  status code.

- route: /tickets/:id
- requires:
  - [Dana's newest ticket](../../fixtures/dana-newest-ticket.md)
- params:
  - id — the ticket id, such as `TD-15`
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/[id]/+page.svelte` @e2b66b39104b
- code: `repo://gamma/packages/protobuf/src/sla.ts` @9df4b2459185
- detail: [Ticket status](../../concepts/ticket-status.md)

The claims of the components below read the ticket Dana has just opened, reached from its card,
the first on Home: an open, unassigned Software ticket at Normal priority with no comment and no
file. The interactions read tickets their fixtures create.

## Components

### all-tickets-link

- role: link
- name: All tickets
- verify: visible(locator="#all-tickets-link", text="All tickets")
- leads-to: [My tickets](my-tickets.md)

### status-badge

- selector: span.badge
- role: generic
- name: none
- verify: visible(locator="#status-badge", text="Open")
- code: `repo://gamma/packages/common/src/components/StatusBadge.svelte` @1600a069201f

### header-row

- selector: div.row
- role: generic
- name: none
- verify: visible(locator="#header-row", text="Normal")
- code: `repo://gamma/packages/common/src/components/PriorityChip.svelte` @df1441a4f506

### description

- selector: section.card
- role: generic
- name: none
- verify: visible(locator="#description", count=1)
- code: `repo://gamma/packages/common/src/components/Markdown.svelte` @3d1ff60ecaf5
- code: `repo://gamma/packages/common/src/markdown.ts::renderMarkdown` @14e2ff6b48e5

### attachments-heading

- role: heading
- name: Attachments
- verify: visible(locator="#attachments-heading", count=0)
- states: shown only while the ticket or its comments carry files
  - verify: hidden(locator="#attachments-heading")

### page-body

- selector: main.container
- role: generic
- name: none
- verify: visible(locator="#page-body", text="@dana-newest-ticket.title")
- states: says no agent has the new ticket yet
  - verify: visible(locator="#page-body", text="Assigned to nobody yet")
- code: `repo://gamma/packages/common/src/components/AttachmentList.svelte` @4ae39797bf71
- code: `repo://gamma/packages/common/src/server/attachments.ts::ticketAttachments` @04f4e939d2f2
- code: `repo://gamma/packages/common/src/components/SlaCountdown.svelte` @fc603efe37be
- code: `repo://gamma/packages/common/src/components/sla_countdown_timer.svelte` @567e51fbeac5
- code: `repo://gamma/packages/common/src/format.ts::formatDuration` @e5ea201ebcf0
- code: `repo://gamma/packages/common/src/format.ts::formatDateTime` @e5ea201ebcf0
- code: `repo://gamma/packages/protobuf/src/gen/sla/v1/sla_pb.ts::SlaService` @150d280e03a9

### conversation-heading

- role: heading
- name: Conversation
- verify: visible(locator="#conversation-heading", text="Conversation")

### comment

- selector: ul.comment-thread
- role: list
- name: none
- verify: visible(locator="#comment", count=0)
- states: shown once someone commented, and the seeded ticket has no comment yet
  - verify: hidden(locator="#comment")
- code: `repo://gamma/packages/common/src/components/CommentThread.svelte` @a363a95057a7

### own-comment

- selector: li.comment-own
- role: listitem
- name: none
- verify: visible(locator="#own-comment", count=0)
- states: shown only once the customer replied
  - verify: hidden(locator="#own-comment")

### reopen-button

- role: button
- name: Reopen this ticket
- verify: visible(locator="#reopen-button", count=0)
- states: shown only on a resolved ticket
  - verify: hidden(locator="#reopen-button")

### reply-field

- role: textbox
- name: Reply
- verify: value(locator="#reply-field", equals="")
- code: `repo://gamma/packages/common/src/components/TextAreaField.svelte` @516d3b8429d8

### send-reply-button

- role: button
- name: Send reply
- verify: visible(locator="#send-reply-button", text="Send reply")

### notice

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#notice", count=0)
- states: shown only after an act the server accepted
  - verify: hidden(locator="#notice")
- code: `repo://gamma/packages/common/src/components/FormMessage.svelte` @d3816c87cf84

### form-error

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- states: shown only after an act the server refused
  - verify: hidden(locator="#form-error")
- code: `repo://gamma/packages/common/src/server/errors.ts::failed` @8a893fe70bb3

## Interactions

### open-replied-ticket

- on: [Conversation heading](#conversation-heading)
- trigger: navigate
- role: heading
- name: Conversation
- fixture: replied-ticket
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets/@replied-ticket.id")
- does:
  - titles the page with the ticket's title
- verify: title(equals="@replied-ticket.title")
- does:
  - shows the ticket open, at Normal priority, in the Software category
- verify: visible(locator="#status-badge", text="Open")
- verify: visible(locator="#header-row", text="Normal")
- verify: visible(locator="#page-body", text="Software")
- does:
  - says no agent has the ticket yet
- verify: visible(locator="#page-body", text="Assigned to nobody yet")
- does:
  - shows both deadline chips, which read "no deadline" until the SLA service has set them
- verify: visible(locator="#page-body", text="First response")
- verify: visible(locator="#page-body", text="Resolution")
- does:
  - shows the description the ticket was opened with
- verify: visible(locator="#description", text="Opened by the book fixture.")
- does:
  - shows Alex's reply under Conversation with Alex's name
- verify: visible(locator="#comment", text="@replied-ticket.reply")
- verify: visible(locator="#comment", text="Alex Agent")
- does:
  - offers no reopen button, because the ticket is not resolved
- verify: visible(locator="#reopen-button", count=0)
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/[id]/+page.server.ts::load` @2cf28969f126

### open-resolved-ticket

- on: [Conversation heading](#conversation-heading)
- trigger: navigate
- role: heading
- name: Conversation
- fixture: dana-resolved-ticket
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets/@dana-resolved-ticket.id")
- does:
  - shows the resolved status
- verify: visible(locator="#status-badge", text="Resolved")
- does:
  - offers to reopen the ticket
- verify: visible(locator="#reopen-button", text="Reopen this ticket")
- does:
  - names Alex as the assignee
- verify: visible(locator="#page-body", text="Assigned to Alex Agent")

### type-reply

- on: [Reply field](#reply-field)
- trigger: fill(value="Thanks, the headset works now")
- role: textbox
- name: Reply
- fixture: replied-ticket
- arrange: visit(path="/tickets/@replied-ticket.id")
- keyboard: Tab to focus, then type
- verify: focusable(locator="#reply-field")
- does:
  - the reply field holds the typed reply
- verify: value(locator="#reply-field", equals="Thanks, the headset works now")

### open-ticket-to-answer

- on: [Conversation heading](#conversation-heading)
- trigger: navigate
- role: heading
- name: Conversation
- fixture: dana-ticket-to-answer
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets/@dana-ticket-to-answer.id")
- does:
  - shows Alex's reply, waiting for Dana's answer
- verify: visible(locator="#comment", text="@dana-ticket-to-answer.reply")

### type-answer

- on: [Reply field](#reply-field)
- trigger: fill(value="Thanks, the headset works now")
- role: textbox
- name: Reply
- fixture: dana-ticket-to-answer
- arrange: visit(path="/tickets/@dana-ticket-to-answer.id")
- keyboard: Tab to focus, then type
- verify: focusable(locator="#reply-field")
- does:
  - the reply field holds the answer
- verify: value(locator="#reply-field", equals="Thanks, the headset works now")

### send-reply

- on: [Send reply button](#send-reply-button)
- trigger: click
- role: button
- name: Send reply
- fixture: dana-ticket-to-answer
- arrange: visit(path="/tickets/@dana-ticket-to-answer.id")
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#send-reply-button")
- when: the reply field holds a reply
  - arrange: fill(locator="#reply-field", value="Thanks, the headset works now")
- does:
  - confirms with "Reply sent."
- verify: visible(locator="#notice", text="Reply sent.")
- does:
  - adds the reply to the conversation as Dana's own comment
- verify: visible(locator="#own-comment", text="Thanks, the headset works now")
- does:
  - empties the reply field
- verify: value(locator="#reply-field", equals="")

### send-blank-reply

- on: [Send reply button](#send-reply-button)
- trigger: click
- role: button
- name: Send reply
- fixture: dana-ticket-to-answer
- arrange: visit(path="/tickets/@dana-ticket-to-answer.id")
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#send-reply-button")
- when: the reply field holds only spaces
  - arrange: fill(locator="#reply-field", value="   ")
- extends: [send-reply](#send-reply)
- does:
  - refuses the reply with "Write a reply first." and adds no comment
- verify: visible(locator="#form-error", text="Write a reply first.")
- verify: visible(locator="#own-comment", count=0)

### open-ticket-to-reopen

- on: [Conversation heading](#conversation-heading)
- trigger: navigate
- role: heading
- name: Conversation
- fixture: dana-ticket-to-reopen
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets/@dana-ticket-to-reopen.id")
- does:
  - shows the ticket resolved, with its reopen button
- verify: visible(locator="#status-badge", text="Resolved")

### reopen

- on: [Reopen button](#reopen-button)
- trigger: click
- role: button
- name: Reopen this ticket
- fixture: dana-ticket-to-reopen
- arrange: visit(path="/tickets/@dana-ticket-to-reopen.id")
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#reopen-button")
- does:
  - confirms with "Ticket reopened."
- verify: visible(locator="#notice", text="Ticket reopened.")
- does:
  - the ticket leaves the resolved status, so the reopen button goes
- verify: hidden(locator="#reopen-button")

### go-to-all-tickets

- on: [All tickets link](#all-tickets-link)
- trigger: click
- role: link
- name: All tickets
- fixture: replied-ticket
- arrange: visit(path="/tickets/@replied-ticket.id")
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="#all-tickets-link", activates="Enter")
- does:
  - opens My tickets, which lists the ticket
- verify: visible(locator="my-tickets.md#ticket-list", text="@replied-ticket.title")

## Screen states

### open

- shows:
  - [Conversation heading](#conversation-heading)
  - [Reply field](#reply-field)
  - [Send reply button](#send-reply-button)
  - [Reopen button](#reopen-button) absent
- fixture: replied-ticket

### resolved

- shows:
  - [Conversation heading](#conversation-heading)
  - [Reopen button](#reopen-button)
  - [Reply field](#reply-field)
- fixture: dana-resolved-ticket

## Passages

### send-the-reply

- from: [Open](#open)
- steps:
  - [send-reply](#send-reply)
- to: [Open](#open)
- requests:
  - POST /tickets/{id}
  - GET /tickets/{id}/__data.json

### reopen-the-ticket

- from: [Resolved](#resolved)
- steps:
  - [reopen](#reopen)
- to: [Open](#open)
- requests:
  - POST /tickets/{id}
  - GET /tickets/{id}/__data.json

### back-to-my-tickets

- from: [Open](#open)
- steps:
  - [go-to-all-tickets](#go-to-all-tickets)
- to: [Loaded](my-tickets.md#loaded)
- requests:
  - GET /tickets/__data.json
