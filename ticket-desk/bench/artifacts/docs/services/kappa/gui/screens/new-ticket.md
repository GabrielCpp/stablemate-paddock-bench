---
type: screen
slug: new-ticket
title: New ticket
---
# New ticket

- route: newTicket
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer files a ticket
- params:
  - none
- code: `repo://kappa/lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen` @f2d9b0bde761

The form a customer files a ticket with. It opens from the "New ticket" button on
[My tickets](ticket-list.md), over the shell. It loads the customer's devices with
`GET /v1/assets` on arrival and offers each one as a chip, labelled "<model> (<tag>)". A device
list that fails to load leaves the device section out.

The form starts with an empty title and description, the category Software and the priority
Normal. The [ticket form rules](../../concepts/ticket-form-rules.md) say when a field shows an
error and when the form submits. "Open ticket" sends `POST /v1/tickets` with the trimmed title
and description, the category, the priority, the chosen device and every photo that finished
uploading. On success the form is replaced by [Ticket](ticket-detail.md) for the new ticket,
so Back from there returns to the list. A refused submit shows "Something went wrong:
<reason>" in a snackbar and keeps the form.

Typing a title of three or more characters, after leading and trailing spaces are trimmed,
asks `GET /v1/articles:suggest` for articles 400 ms after the last keystroke. The answer shows
under the title as "These articles may help", and a tap opens the article. A shorter title
clears the suggestions.

"Add a photo" opens a sheet with "Take a photo" and "Choose from gallery". A picked photo
uploads at once as a draft attachment, as the [photo attachments](../../concepts/photo-attachments.md)
concept says, and shows under "Attachments" as Uploading, then Ready or Upload failed. "Open
ticket" stays disabled while any photo is uploading.

A field's error is part of what a screen reader reads for the field: the title field reads
"Title" alone on the untouched form and "Title" followed by its error once one shows. Typing in
one field shows the other field's error while that field is still empty. The form
lives only while the screen is open, so leaving with Back and tapping "New ticket" again starts
a blank form. Each check below that types a title starts that way.

## Components

### title-field

- role: textbox
- name: `Title{error}`
- verify: visible(locator="#title-field")
- code: `repo://kappa/lib/core/http/gateway_http.dart::GatewayHttp` @d256e5344b82

### description-field

- role: textbox
- name: `Description{error}`
- verify: visible(locator="#description-field")
- code: `repo://kappa/lib/core/http/gateway_exception.dart::GatewayException` @6bf2dad7aa5e

### category-heading

- role: heading
- name: Category
- verify: visible(locator="#category-heading")
- code: `repo://kappa/lib/core/config/ticket_status.dart::selectableCategories` @65f84e4b2804

### software-chip

- role: button
- name: Software
- verify: visible(locator="#software-chip")

### thinkbook-chip

- role: button
- name: ThinkBook 14 (LT-1002)
- verify: visible(locator="#thinkbook-chip")
- code: `repo://kappa/lib/api/zeta_api.dart` @a6a6d2fa3568

### add-photo-button

- role: button
- name: Add a photo
- verify: visible(locator="#add-photo-button")
- code: `repo://kappa/lib/state/tickets/photo_picker.dart::ImagePickerPhotoPicker` @e13cdf13753f

### take-photo-option

- role: button
- name: Take a photo
- verify: hidden(locator="#take-photo-option")

### gallery-option

- role: button
- name: Choose from gallery
- verify: hidden(locator="#gallery-option")
- code: `repo://kappa/lib/core/http/storage_url.dart::reachableStorageUrl` @a9458bac836d

The two photo options live in a sheet that only "Add a photo" opens.

### submit-button

- role: button
- name: Open ticket
- verify: visible(locator="#submit-button")
- code: `repo://kappa/lib/core/http/http_providers.dart::gatewayClient` @d3088e8d3002

### new-ticket-back-button

- role: button
- name: Back
- verify: visible(locator="#new-ticket-back-button")

### title-required-error

- role: status
- name: Enter a title
- verify: hidden(locator="#title-required-error")

### description-required-error

- role: status
- name: Describe the problem
- verify: hidden(locator="#description-required-error")

### title-too-long-error

- role: status
- name: Keep the title under 120 characters
- verify: hidden(locator="#title-too-long-error")

The untouched form shows none of the three errors, though its title and description are empty.

### suggestions-heading

- role: heading
- name: These articles may help
- verify: hidden(locator="#suggestions-heading")

With no title typed, the form suggests no article.

## Screen states

### blank

- fixture: signed-in-customer
- shows:
  - [Category heading](#category-heading)
  - [Submit button](#submit-button)
  - [Add photo button](#add-photo-button)
  - [Suggestions heading](#suggestions-heading) absent
- code: `repo://kappa/lib/state/tickets/new_ticket_view_model.dart::NewTicketViewState` @84d864e2a10a

## Interactions

### submit-the-empty-form

- on: [Submit button](#submit-button)
- trigger: click
- role: button
- name: Open ticket
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows "Enter a title" under the title field
- verify: visible(locator="#title-required-error")
- does:
  - shows "Describe the problem" under the description field
- verify: visible(locator="#description-required-error")
- does:
  - keeps the form open
- verify: visible(locator="#submit-button")
- code: `repo://kappa/lib/state/tickets/new_ticket_view_model.dart::NewTicketViewModel` @84d864e2a10a

### type-a-blank-title

- on: [Title field](#title-field)
- trigger: fill(value="   ")
- role: textbox
- name: `Title{error}`
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="#new-ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- does:
  - a title of spaces alone counts as no title and shows "Enter a title"
- verify: visible(locator="#title-required-error")

### type-a-120-character-title

- on: [Title field](#title-field)
- trigger: fill(value="Laptop screen flickers after the update and the external monitor goes dark every few minutes while on battery power okay")
- role: textbox
- name: `Title{error}`
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="#new-ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- does:
  - a title of exactly 120 characters shows no length error
- verify: hidden(locator="#title-too-long-error")
- does:
  - a typed title shows no "Enter a title"
- verify: hidden(locator="#title-required-error")

### type-a-121-character-title

- on: [Title field](#title-field)
- trigger: fill(value="Laptop screen flickers after the update and the external monitor goes dark every few minutes while on battery power okays")
- role: textbox
- name: `Title{error}`
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="#new-ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- does:
  - a title of 121 characters shows "Keep the title under 120 characters"
- verify: visible(locator="#title-too-long-error")

### type-a-two-letter-title

- on: [Title field](#title-field)
- trigger: fill(value="Wi")
- role: textbox
- name: `Title{error}`
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="#new-ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- does:
  - a title shorter than three characters asks for no suggestions
- verify: hidden(locator="#suggestions-heading")

### type-a-title-that-matches-an-article

- on: [Title field](#title-field)
- trigger: fill(value="Wi-Fi keeps dropping")
- role: textbox
- name: `Title{error}`
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="#new-ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- does:
  - lists suggested articles under the title
- verify: visible(locator="#suggestions-heading")

### file-the-ticket

- on: [Submit button](#submit-button)
- trigger: click
- role: button
- name: Open ticket
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="#new-ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- arrange: fill(locator="#title-field", value="Printer jams @signed-in-customer.stamp")
- arrange: fill(locator="#description-field", value="Paper jams on every second page.")
- does:
  - opens the new ticket, titled as typed
- verify: visible(locator="ticket-detail.md#ticket-title", text="Printer jams @signed-in-customer.stamp")
- does:
  - files it under the default category, Software
- verify: visible(locator="ticket-detail.md#software-category")
- code: `repo://kappa/lib/core/http/gateway_client.dart::GatewayClient` @efd38ecaf424

### open-the-photo-sheet

- on: [Add photo button](#add-photo-button)
- trigger: click
- role: button
- name: Add a photo
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="ticket-detail.md#ticket-back-button")
- arrange: click(locator="ticket-list.md#new-ticket-button")
- does:
  - offers the camera
- verify: visible(locator="#take-photo-option")
- does:
  - offers the gallery
- verify: visible(locator="#gallery-option")
- code: `repo://kappa/lib/state/tickets/attachment_uploader.dart::AttachmentUploader` @7dd728375dd6

## Passages

### file-a-printer-ticket

- from: [Blank](#blank)
- steps:
  - [File the ticket](#file-the-ticket)
- to: [Open for replies](ticket-detail.md#open-for-replies)
