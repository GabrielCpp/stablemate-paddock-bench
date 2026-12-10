---
type: screen
slug: ticket-detail
title: Ticket
---
# Ticket

- route: ticketDetail
- requires:
  - [Customer with a fresh ticket](../../fixtures/customer-with-ticket.md) — a signed-in customer whose newest ticket is one the walk may change
- params:
  - id — the ticket id, from the card, the banner or the notification that opened the screen
- code: `repo://kappa/lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen` @eeee575ed051

One ticket, read with `GET /v1/tickets/{id}` on arrival and on pull-to-refresh. The screen also
reloads when the [notification poll](../../concepts/notification-polling.md) brings a
notification about this ticket. A reload that fails keeps what the screen had.

From the top, the screen shows the title as a heading, the [status chip](../../concepts/ticket-status.md),
the category, the ticket id, "Assigned to <agent>" or "Not assigned yet", and the description.
A "Service level" block lists "First response by <time>" and "Resolution by <time>", each
followed by "(Past due)" once breached, and "Timer paused while we wait for you" while the clock
is paused. The block is left out when the gateway sends none of the three. A "Devices" block
lists each linked device by model and tag. "Attachments" lists each file with its size and, for
a file still being scanned or refused by the scan, "Scan pending" or "Blocked". Only a
downloadable file can be tapped, and the tap asks `GET /v1/attachments/{id}/url` and opens the
file outside the app. "Comments" lists the replies, the customer's own as "You" on the right
and the agent's by name on the left, each with its time.

The gateway decides two things per ticket. While `can_comment` holds, a reply box sits at the
bottom of the screen. While `can_reopen` holds, a "Reopen ticket" button sits under the
attachments, and a tap sends `POST /v1/tickets/{id}:reopen`. A ticket is resolved or reopened
only by support, so the walk cannot arrange a resolved ticket of its own. The reopen act stays
unchecked for that reason.

## Components

### ticket-title

- role: heading
- name: `{title}`
- verify: visible(locator="#ticket-title", text="Printer jams @customer-with-ticket.stamp")

### software-category

- role: status
- name: Received Software
- verify: visible(locator="#software-category")

The fresh ticket is filed under the default category, which reads "Software". The status, the
category and the ticket reference read together as one line, "Received", "Software", then the
reference.

### unassigned-note

- role: status
- name: Not assigned yet
- verify: visible(locator="#unassigned-note")
- code: `repo://kappa/lib/features/tickets/widgets/widgets.dart` @90712740fdf9

### reopen-button

- role: button
- name: Reopen ticket
- verify: hidden(locator="#reopen-button")
- code: `repo://kappa/lib/features/tickets/widgets/reopen_button.dart::ReopenButton` @a7363525bb94

The gateway offers no reopen on a ticket that is still open, so the fresh ticket shows no
"Reopen ticket".

### no-attachments-note

- role: status
- name: No attachments
- verify: visible(locator="#no-attachments-note")
- code: `repo://kappa/lib/features/tickets/widgets/attachment_tile.dart::AttachmentTile` @db4a14d8cd99

### ticket-back-button

- role: button
- name: Back
- verify: visible(locator="#ticket-back-button")

### comments-heading

- role: heading
- name: Comments
- verify: visible(locator="#comments-heading")

### no-comments-note

- role: status
- name: No comments yet
- verify: visible(locator="#no-comments-note")

### reply-box

- role: textbox
- name: Write a reply
- verify: visible(locator="#reply-box")
- code: `repo://kappa/lib/features/tickets/widgets/comment_composer.dart::CommentComposer` @42a6746dc308

The empty reply box at the bottom of the screen. It reads "Write a reply" alone while it is
empty. Once it holds text, a screen reader reads the label and then the text. Sending a reply
empties the box again.

### send-button

- role: button
- name: Send reply
- verify: visible(locator="#send-button")

The button stays disabled while the reply box is empty.

### own-comment

- role: group
- name: `You · {posted}`
- verify: hidden(locator="#own-comment")
- code: `repo://kappa/lib/features/tickets/widgets/comment_tile.dart::CommentTile` @e837cd9a94d6

A reply bubble reads "You · <time>" over the body, and a screen reader reads it as one item.
The fresh ticket has no reply yet.

### devices-heading

- role: heading
- name: Devices
- verify: hidden(locator="#devices-heading")

### thinkbook-device

- role: status
- name: ThinkBook 14 LT-1002
- verify: hidden(locator="#thinkbook-device")

The fresh ticket links no device, so the "Devices" block is left out.

## Screen states

### open-for-replies

- fixture: customer-with-ticket
- shows:
  - [Comments heading](#comments-heading)
  - [Unassigned note](#unassigned-note)
  - [Reply box](#reply-box)
  - [Send button](#send-button) disabled
- code: `repo://kappa/lib/state/tickets/ticket_detail_view_model.dart::TicketDetailViewModel` @183fd6765f5e

The ticket settles in this one look whether or not it has comments yet. The reply box is empty
in it, so "Send reply" takes no tap. A sent reply empties the box, so the screen settles in the
same look after a reply.

## Interactions

### send-the-reply

- on: [Send button](#send-button)
- trigger: click
- role: button
- name: Send reply
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: fill(locator="#reply-box", value="Still jams @customer-with-ticket.stamp")
- does:
  - posts the reply and shows it as the customer's own comment
- verify: visible(locator="#own-comment", text="Still jams @customer-with-ticket.stamp")
- does:
  - replaces "No comments yet" with the comment list
- verify: hidden(locator="#no-comments-note")
- code: `repo://kappa/lib/state/tickets/ticket_detail_store.dart::TicketDetailStore` @4f04adb08520

The tap reaches the gateway only because the typed text enabled the button. The box empties
once the gateway keeps the reply, which the [Open for replies](#open-for-replies) state reads
after the reply.

### go-back

- on: [Ticket back button](#ticket-back-button)
- trigger: click
- role: button
- name: Back
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - returns to the screen the ticket opened from, which no longer shows the ticket
- verify: hidden(locator="#comments-heading")

## Passages

### back-to-my-tickets

- from: [Open for replies](#open-for-replies)
- steps:
  - [Go back](#go-back)
- to: [Loaded](ticket-list.md#loaded)

### back-to-my-devices

- from: [Open for replies](#open-for-replies)
- steps:
  - [Go back](#go-back)
- to: [Loaded](devices.md#loaded)
