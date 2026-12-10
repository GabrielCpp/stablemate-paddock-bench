---
type: screen
slug: new-ticket
title: New ticket
---
# New ticket

The form a customer opens a ticket with. The customer gives a title, a description, a category,
a priority, an optional device of theirs and optional files. While the customer types the title,
the page asks the help centre for articles that match it and lists them under "These articles
may already help", each opening in a new tab. Opening the ticket leads to its
[ticket page](ticket.md).

The rules the form applies:

- A customer may choose only the priorities Low and Normal. Normal is the default. High and
  Critical are left to agents.
- The category starts as Software. Arriving with `?asset=<id>` from
  [My devices](my-devices.md) starts it as Hardware and selects that device when it is one of
  the customer's. An id that is not one of theirs still starts the category as Hardware and
  selects no device.
- Suggestions are asked for each time the title or the category changes and the typing pauses.
  A title shorter than three characters, after trimming, asks the help centre nothing and shows
  no suggestions.
- A title made only of spaces is refused with "A title is required." The browser itself refuses
  an empty title, because the field is required.
- Each chosen file is uploaded at once through [the upload route](../../concepts/attachments.md)
  and listed by name and size. An empty file is refused.

- route: /tickets/new
- requires:
  - [Signed-in Dana](../../fixtures/signed-in-dana.md)
- params:
  - asset — optional id of one of the customer's devices, such as `AS-2`
- requests:
  - POST /tickets/new
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/new/+page.svelte` @1f5261502a2f
- code: `repo://gamma/packages/protobuf/src/asset.ts` @1550b73454fe
- code: `repo://gamma/packages/protobuf/src/attachment.ts` @f147cfcafc52
- detail: [Attachments](../../concepts/attachments.md)

## Components

### form-heading

- role: heading
- name: Open a ticket
- verify: visible(locator="#form-heading", text="Open a ticket")

### title-field

- role: textbox
- name: Title
- verify: attribute(locator="#title-field", name="placeholder", equals="What is wrong?")
- code: `repo://gamma/packages/common/src/components/TextField.svelte` @955df94f9f6a

### description-field

- role: textbox
- name: Description
- verify: value(locator="#description-field", equals="")
- code: `repo://gamma/packages/common/src/components/TextAreaField.svelte` @516d3b8429d8

### category-select

- role: combobox
- name: Category
- verify: value(locator="#category-select", equals="2")
- code: `repo://gamma/packages/common/src/domain.ts::categoryLabels` @b5087eb472b9

### priority-select

- role: combobox
- name: Priority
- verify: value(locator="#priority-select", equals="2")
- code: `repo://gamma/packages/common/src/domain.ts::customerPriorities` @b5087eb472b9

### device-select

- role: combobox
- name: Device
- verify: value(locator="#device-select", equals="")
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/new/+page.server.ts::load` @2642871ce89b
- code: `repo://gamma/packages/protobuf/src/gen/asset/v1/asset_pb.ts::AssetService` @ea18ab0743a4

### attachments-input

- role: button
- name: Attachments
- verify: actionable(locator="#attachments-input")
- code: `repo://gamma/packages/common/src/components/UploadField.svelte` @35eb51f1c9e7

### uploaded-file

- selector: ul.attachment-list
- role: list
- name: none
- verify: visible(locator="#uploaded-file", count=0)
- states: empty and not drawn until a file is uploaded
  - fixture: signed-in-dana
  - verify: hidden(locator="#uploaded-file")

### upload-problem

- selector: span.field-error
- role: alert
- name: none
- verify: visible(locator="#upload-problem", count=0)
- states: absent until an upload is refused
  - fixture: signed-in-dana
  - verify: hidden(locator="#upload-problem")

### suggestions

- selector: div.notice
- role: generic
- name: none
- verify: visible(locator="#suggestions", count=0)
- states: absent until a title of three characters or more matches an article
  - fixture: signed-in-dana
  - verify: hidden(locator="#suggestions")

### open-ticket-button

- role: button
- name: Open ticket
- verify: visible(locator="#open-ticket-button", text="Open ticket")

### cancel-link

- role: link
- name: Cancel
- verify: visible(locator="#cancel-link", text="Cancel")
- leads-to: [My tickets](my-tickets.md)

### form-error

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- states: absent until the server refuses the form
  - fixture: signed-in-dana
  - verify: hidden(locator="#form-error")
- code: `repo://gamma/packages/common/src/components/FormMessage.svelte` @d3816c87cf84

## Interactions

### type-a-matching-title

- on: [Title field](#title-field)
- trigger: fill(value="VPN")
- role: textbox
- name: Title
- keyboard: Tab to focus, then type
- verify: focusable(locator="#title-field")
- when: the category is Network
  - arrange: select(locator="#category-select", option="Network")
- does:
  - a three-character title is long enough, so the page lists the matching network article
- verify: visible(locator="#suggestions", text="Connect to the VPN from home")
- code: `repo://gamma/apps/customer-ui/src/routes/tickets/new/+page.server.ts::actions` @2642871ce89b

### type-a-short-title

- on: [Title field](#title-field)
- trigger: fill(value="VP")
- role: textbox
- name: Title
- keyboard: Tab to focus, then type
- verify: focusable(locator="#title-field")
- when: the category is Network
  - arrange: select(locator="#category-select", option="Network")
- extends: [type-a-matching-title](#type-a-matching-title)
- does:
  - a two-character title is too short, so no suggestion shows
- verify: visible(locator="#suggestions", count=0)

### type-fresh-title

- on: [Title field](#title-field)
- trigger: fill(value="@fresh-ticket-title.title")
- role: textbox
- name: Title
- fixture: fresh-ticket-title
- keyboard: Tab to focus, then type
- verify: focusable(locator="#title-field")
- does:
  - the title field holds the typed title
- verify: value(locator="#title-field", equals="@fresh-ticket-title.title")

### attach-a-file

- on: [Attachments input](#attachments-input)
- trigger: upload(file="docs/services/customer-ui/files/router-log.txt")
- role: button
- name: Attachments
- fixture: signed-in-dana
- keyboard: Tab to focus, Enter or Space to open the file picker
- verify: focusable(locator="#attachments-input")
- does:
  - the file is uploaded and listed with its size
- verify: visible(locator="#uploaded-file", text="router-log.txt 25 B")
- code: `repo://gamma/apps/customer-ui/src/routes/api/attachments/+server.ts::POST` @0ed43bc9726a
- code: `repo://gamma/packages/common/src/server/endpoints.ts::handleUpload` @bf243b4000e6
- code: `repo://gamma/packages/common/src/format.ts::formatSize` @e5ea201ebcf0
- code: `repo://gamma/packages/protobuf/src/gen/attachment/v1/attachment_pb.ts::AttachmentService` @9524682bd8f4

### attach-an-empty-file

- on: [Attachments input](#attachments-input)
- trigger: upload(file="docs/services/customer-ui/files/empty.txt")
- role: button
- name: Attachments
- fixture: signed-in-dana
- keyboard: Tab to focus, Enter or Space to open the file picker
- verify: focusable(locator="#attachments-input")
- extends: [attach-a-file](#attach-a-file)
- does:
  - an empty file is refused by name and nothing is listed
- verify: visible(locator="#upload-problem", text="empty.txt: Choose a file to upload.")
- verify: visible(locator="#uploaded-file", count=0)

### submit-ticket

- on: [Open ticket button](#open-ticket-button)
- trigger: click
- role: button
- name: Open ticket
- fixture: fresh-ticket-title
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#open-ticket-button")
- when: the title holds a title no ticket has yet
  - arrange: fill(locator="#title-field", value="@fresh-ticket-title.title")
- does:
  - opens the ticket and leads to its page, which shows the title
- verify: visible(locator="ticket.md#page-body", text="@fresh-ticket-title.title")

### submit-blank-title

- on: [Open ticket button](#open-ticket-button)
- trigger: click
- role: button
- name: Open ticket
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#open-ticket-button")
- when: the title holds only spaces
  - arrange: fill(locator="#title-field", value="   ")
- extends: [submit-ticket](#submit-ticket)
- does:
  - refuses the ticket and stays on the form with "A title is required."
- verify: visible(locator="#form-error", text="A title is required.")

### open-for-own-device

- on: [Device select](#device-select)
- trigger: navigate
- role: combobox
- name: Device
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets/new?asset=AS-2")
- does:
  - selects Dana's laptop AS-2 as the device
- verify: value(locator="#device-select", equals="AS-2")
- does:
  - starts the category as Hardware
- verify: value(locator="#category-select", equals="1")

### open-for-unknown-device

- on: [Device select](#device-select)
- trigger: navigate
- role: combobox
- name: Device
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/tickets/new?asset=AS-999")
- does:
  - selects no device, because AS-999 is not one of Dana's
- verify: value(locator="#device-select", equals="")
- does:
  - still starts the category as Hardware
- verify: value(locator="#category-select", equals="1")

## Screen states

### blank-form

- shows:
  - [Form heading](#form-heading)
  - [Title field](#title-field)
  - [Open ticket button](#open-ticket-button)
- fixture: signed-in-dana

## Passages

### attach-the-router-log

- from: [Blank form](#blank-form)
- steps:
  - [attach-a-file](#attach-a-file)
- to: [Blank form](#blank-form)
- requests:
  - POST /api/attachments
  - POST /tickets/new

### open-the-ticket

- from: [Blank form](#blank-form)
- steps:
  - [submit-ticket](#submit-ticket)
- to: [Open](ticket.md#open)
- requests:
  - POST /tickets/new
  - GET /tickets/{id}/__data.json
