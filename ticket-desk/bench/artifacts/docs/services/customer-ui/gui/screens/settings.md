---
type: screen
slug: settings
title: Settings
---
# Settings

The customer's notification settings: a language, a time zone, and a table with one row per kind
of notification and one checkbox per channel, Push, Text and Inbox. Saving stores the whole
form at once: each checkbox that is ticked turns its channel on for its kind, and each one that
is not turns it off. A kind the customer never saved shows all three channels ticked. See
[Notifications](../../concepts/notifications.md) for the kinds.

Every checkbox in a row is labelled only by its channel, so eight checkboxes share the name
"Push", eight "Text" and eight "Inbox". A screen reader cannot tell the rows apart from the
label alone.

A save stores what the form held, but the page then clears the Language and Time zone fields.
They show the stored values again only after the page is reloaded. A second save before that
reload stores both as empty. This is a defect of the page, not a rule: the form resets itself
after a successful save and the page never refills the two fields.

- route: /settings
- requires:
  - [Signed-in Dana](../../fixtures/signed-in-dana.md)
- params:
  - none
- detail: [Notifications](../../concepts/notifications.md)
- code: `repo://gamma/apps/customer-ui/src/routes/settings/+page.svelte` @418af69fa67b

## Components

### settings-heading

- role: heading
- name: Notification settings
- verify: visible(locator="#settings-heading", text="Notification settings")

### language-field

- role: textbox
- name: Language
- verify: value(locator="#language-field", equals="en")
- code: `repo://gamma/packages/common/src/components/TextField.svelte` @955df94f9f6a
- code: `repo://gamma/packages/protobuf/src/gen/user/v1/user_pb.ts::UserService` @841f4b2bf2fe

### time-zone-field

- role: textbox
- name: Time zone
- verify: value(locator="#time-zone-field", matches="^Europe/")

### kind-table

- selector: main.container
- role: generic
- name: none
- verify: visible(locator="#kind-table", text="A ticket is assigned")
- states: lists the kinds from assignments to reports
  - verify: visible(locator="#kind-table", text="A report is ready")
- code: `repo://gamma/apps/customer-ui/src/routes/settings/+page.server.ts::load` @27bde56590b1
- code: `repo://gamma/packages/common/src/components/CheckboxField.svelte` @4f256e3c1a2d
- code: `repo://gamma/packages/common/src/domain.ts::notificationKinds` @b5087eb472b9

### save-button

- role: button
- name: Save
- verify: visible(locator="#save-button", text="Save")

### notice

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#notice", count=0)
- states: shown only after a save the server accepted
  - verify: hidden(locator="#notice")

## Interactions

### type-time-zone

- on: [Time zone field](#time-zone-field)
- trigger: fill(value="@other-time-zone.zone")
- role: textbox
- name: Time zone
- fixture: other-time-zone
- keyboard: Tab to focus, then type
- verify: focusable(locator="#time-zone-field")
- does:
  - the field holds the typed time zone
- verify: value(locator="#time-zone-field", equals="@other-time-zone.zone")

### save

- on: [Save button](#save-button)
- trigger: click
- role: button
- name: Save
- fixture: other-time-zone
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#save-button")
- when: the time zone field holds a zone Dana's preferences do not hold
  - arrange: fill(locator="#time-zone-field", value="@other-time-zone.zone")
- does:
  - confirms with "Preferences saved."
- verify: visible(locator="#notice", text="Preferences saved.")

### reopen-settings

- on: [Time zone field](#time-zone-field)
- trigger: navigate
- role: textbox
- name: Time zone
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/settings")
- does:
  - shows the stored language
- verify: value(locator="#language-field", equals="en")

## Screen states

### loaded

- shows:
  - [Settings heading](#settings-heading)
  - [Language field](#language-field)
  - [Time zone field](#time-zone-field)
  - [Save button](#save-button)
- fixture: signed-in-dana

## Passages

### save-the-preferences

- from: [Loaded](#loaded)
- steps:
  - [save](#save)
- to: [Loaded](#loaded)
- requests:
  - POST /settings
  - GET /settings/__data.json
