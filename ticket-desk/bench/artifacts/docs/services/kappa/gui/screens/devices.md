---
type: screen
slug: devices
title: My devices
---
# My devices

- route: devices
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer sees their devices
- params:
  - none
- code: `repo://kappa/lib/features/devices/screens/devices_screen.dart::DevicesScreen` @c8cd8bedef10

The fourth tab of the [main shell](../../concepts/main-shell.md). It lists the devices
`GET /v1/assets` says are assigned to the customer, one card each. A card shows the model, then
"<tag> · <kind> · <location>", then "Warranty until <date>" when the device has a warranty end,
and a "Report a problem" button that opens [Report a problem](report-problem.md) for that
device. A customer with no device sees "No devices are assigned to you.".

Every card's button carries the same label, so a test can tell the cards apart only by the
model text above the button. The app sets no test id per device.

## Components

### devices-title

- role: heading
- name: My devices
- verify: visible(locator="#devices-title")

### thinkbook-card

- role: heading
- name: ThinkBook 14
- verify: visible(locator="#thinkbook-card")

### thinkbook-details

- role: status
- name: LT-1002 · laptop · Paris HQ, desk 7A
- verify: visible(locator="#thinkbook-details", text="LT-1002 · laptop · Paris HQ, desk 7A")

### pixel-card

- role: heading
- name: Pixel 9
- verify: visible(locator="#pixel-card")

### report-button

- role: button
- name: Report a problem
- verify: visible(locator="#report-button")
- leads-to: [Report a problem](report-problem.md)

## Screen states

### loaded

- fixture: signed-in-customer
- shows:
  - [Devices title](#devices-title)
  - [Report button](#report-button)
- code: `repo://kappa/lib/state/devices/devices_view_model.dart::DevicesViewModel` @4e48815c1812

## Interactions

### report-a-problem-with-the-first-device

- on: [Report button](#report-button)
- trigger: click
- role: button
- name: Report a problem
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - opens the report form for the device whose button a screen reader reaches first
- verify: visible(locator="report-problem.md#send-report-button")

### open-the-tickets-tab-from-devices

- on: [Tickets tab](home.md#tickets-tab)
- trigger: click
- role: tab
- name: Tickets Tab 2 of 5
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - switches to the customer's ticket list
- verify: visible(locator="ticket-list.md#list-title")

## Passages

### devices-to-my-tickets

- from: [Loaded](#loaded)
- steps:
  - [Open the tickets tab from devices](#open-the-tickets-tab-from-devices)
- to: [Loaded](ticket-list.md#loaded)

### to-the-report-form

- from: [Loaded](#loaded)
- steps:
  - [Report a problem with the first device](#report-a-problem-with-the-first-device)
- to: [Blank](report-problem.md#blank)
