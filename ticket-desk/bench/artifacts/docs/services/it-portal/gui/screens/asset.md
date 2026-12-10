---
type: screen
slug: asset
title: Device
---
# Device

One device: its tag, model, status and holder, the acts that move it through the
[device lifecycle](../../concepts/device-lifecycle.md), its editable details and the history of
every change, each linked to the ticket that caused it. A retired device keeps its page and its
history, and offers no act and no editable detail. The book reaches this page by adding a device
of its own on the [inventory](assets.md), so every act below moves only that device.

Assign takes a holder's user id, typed or picked from the agents the box suggests, and answers
`Device assigned.`; with no id it answers `Choose who holds the device.` Return to stock shows
while someone holds the device and answers `Device returned to stock.` The book cannot read a
seeded user's id, so those two acts stay unchecked.

- route: /assets/:id
- requires:
  - [Fresh device](../../fixtures/portal-asset.md)
- params:
  - `id` — the device id
- detail: [Device lifecycle](../../concepts/device-lifecycle.md)
- code: `repo://gamma/apps/it-portal/src/routes/assets/[id]/+page.svelte` @5e43b2a7e189
- code: `repo://gamma/apps/it-portal/src/routes/assets/[id]/+page.server.ts` @ad326973bc28

## Components

### asset-heading

The tag and the model, beside the status badge. A link above it leads back to the inventory.

- selector: h1
- role: none
- name: none
- verify: visible(locator="#asset-heading", text="@portal-asset.tag ThinkPad T14")

### asset-status

A new device starts In stock.

- selector: span.badge
- role: none
- name: none
- verify: visible(locator="#asset-status", text="In stock")

### asset-strip

Kind, `Serial <serial or none>`, `Location <location or unknown>`,
`Holder <name, id or nobody>` and `Warranty ends <date>`. A new device has nobody holding it
and, with no serial or location given, reads `Serial none` and `Location unknown`.

- selector: div.strip
- role: none
- name: none
- verify: visible(locator="#asset-strip", text="Holder nobody")

### actions-heading

Every control from here to Save shows only while the device is not retired.

- role: heading
- name: Actions
- verify: visible(locator="#actions-heading")

### repair-ticket

The ticket the repair belongs to. It may stay empty.

- role: textbox
- name: Ticket
- verify: value(locator="#repair-ticket", equals="")
- keyboard: reachable by Tab
- verify: focusable(locator="#repair-ticket")

### send-to-repair

Shown while the device is neither in repair nor retired.

- role: button
- name: Send to repair
- verify: visible(locator="#send-to-repair")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#send-to-repair")

### mark-repaired

Shown only while the device is in repair, in place of Send to repair.

- role: button
- name: Mark repaired
- verify: hidden(locator="#mark-repaired")

### retire-reason

- role: textbox
- name: Reason to retire
- verify: value(locator="#retire-reason", equals="")

### retire

- role: button
- name: Retire
- verify: visible(locator="#retire")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#retire")

### details-heading

- role: heading
- name: Details
- verify: visible(locator="#details-heading")

### detail-location

- role: textbox
- name: Location
- verify: visible(locator="#detail-location")

### save-details

- role: button
- name: Save
- verify: visible(locator="#save-details")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#save-details")

### history-heading

The section under it is a table of every change with the columns When, Who, Field, From, To and
Ticket. A change a ticket caused links that ticket.

- role: heading
- name: History
- verify: visible(locator="#history-heading")

### form-notice

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#form-notice", count=0)
- keyboard: none, because the notice is read rather than operated
- states: absent until a form action answers
  - fixture: portal-asset
  - verify: hidden(locator="#form-notice")

## Interactions

### send-to-repair-click

- on: [send-to-repair](#send-to-repair)
- trigger: click
- role: button
- name: Send to repair
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#send-to-repair", activates="Enter")
- does: the device goes into repair and the page says so
  - verify: visible(locator="#form-notice", text="Device is in repair.")
- does: the badge reads In repair
  - verify: visible(locator="#asset-status", text="In repair")
- does: Mark repaired takes the place of Send to repair
  - verify: visible(locator="#mark-repaired")
- code: `repo://gamma/apps/it-portal/src/routes/assets/[id]/+page.server.ts::actions` @ad326973bc28

### mark-repaired-click

- on: [mark-repaired](#mark-repaired)
- trigger: click
- role: button
- name: Mark repaired
- arrange: click(locator="#send-to-repair")
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#mark-repaired", activates="Enter")
- does: the device leaves repair and the page says so
  - verify: visible(locator="#form-notice", text="Device is repaired.")
- does: Send to repair is offered again
  - verify: visible(locator="#send-to-repair")
- code: `repo://gamma/apps/it-portal/src/routes/assets/[id]/+page.server.ts::actions` @ad326973bc28

### retire-click

- on: [retire](#retire)
- trigger: click
- role: button
- name: Retire
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#retire", activates="Enter")
- when: a reason is written
  - arrange: fill(locator="#retire-reason", value="Screen cracked")
- does: the device is retired and the page says so
  - verify: visible(locator="#form-notice", text="Device retired.")
- does: the badge reads Retired
  - verify: visible(locator="#asset-status", text="Retired")
- does: a retired device offers no act and no editable detail
  - verify: hidden(locator="#actions-heading")
- code: `repo://gamma/apps/it-portal/src/routes/assets/[id]/+page.server.ts::actions` @ad326973bc28

### save-details-click

- on: [save-details](#save-details)
- trigger: click
- role: button
- name: Save
- keyboard: Enter in any box of the form submits it
- verify: focusable(locator="#save-details", activates="Enter")
- when: a new location is written
  - arrange: fill(locator="#detail-location", value="Desk 4.12")
- does: the details are saved and the page says so
  - verify: visible(locator="#form-notice", text="Device updated.")
- does: the strip reads the new location
  - verify: visible(locator="#asset-strip", text="Location Desk 4.12")
- code: `repo://gamma/apps/it-portal/src/routes/assets/[id]/+page.server.ts::actions` @ad326973bc28

## Screen states

### loaded

A device in stock or in use: its acts, its details and its history.

- fixture: portal-agent
- shows:
  - [actions-heading](#actions-heading)
  - [send-to-repair](#send-to-repair)
  - [retire](#retire)
  - [details-heading](#details-heading)
  - [history-heading](#history-heading)

### in-repair

- fixture: none, because only a walk that sends its own device to repair reaches this look
- shows:
  - [actions-heading](#actions-heading)
  - [mark-repaired](#mark-repaired)
  - [send-to-repair](#send-to-repair) absent

### retired

- fixture: none, because only a walk that retires its own device reaches this look
- shows:
  - [history-heading](#history-heading)
  - [actions-heading](#actions-heading) absent
  - [details-heading](#details-heading) absent
