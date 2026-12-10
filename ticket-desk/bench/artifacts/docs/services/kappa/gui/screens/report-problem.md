---
type: screen
slug: report-problem
title: Report a problem
---
# Report a problem

- route: reportProblem
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer reports a device problem
- params:
  - id — the device the report is about, from the card on [My devices](devices.md)
- code: `repo://kappa/lib/features/devices/screens/report_problem_screen.dart::ReportProblemScreen` @5895d9d47de2

A short form that files a ticket already linked to one device. As on
[New ticket](new-ticket.md), a field's error is part of what a screen reader reads for the
field. It has "What is wrong?" and
"Description" fields and a "Send report" button. Both fields must hold text once trimmed.
Their errors, "Enter a title" and "Describe the problem", show only after the customer typed
in a field or pressed "Send report".

"Send report" sends `POST /v1/assets/{id}:reportProblem` with the trimmed title and
description. On success a snackbar says "Report sent. A ticket is open." and the form is
replaced by [Ticket](ticket-detail.md) for the new ticket, whose "Devices" block names the
device. A refused report shows "Something went wrong: <reason>" and keeps the form.

## Components

### problem-field

- role: textbox
- name: `What is wrong?{error}`
- verify: visible(locator="#problem-field")

### report-description-field

- role: textbox
- name: `Description{error}`
- verify: visible(locator="#report-description-field")

### send-report-button

- role: button
- name: Send report
- verify: visible(locator="#send-report-button")

### problem-required-error

- role: status
- name: Enter a title
- verify: hidden(locator="#problem-required-error")

### report-description-required-error

- role: status
- name: Describe the problem
- verify: hidden(locator="#report-description-required-error")

The untouched form shows neither error, though both fields are empty.

## Screen states

### blank

- fixture: signed-in-customer
- shows:
  - [Send report button](#send-report-button)
- code: `repo://kappa/lib/state/devices/report_problem_view_model.dart::ReportProblemViewModel` @2070d6bfe518

## Interactions

### send-an-empty-report

- on: [Send report button](#send-report-button)
- trigger: click
- role: button
- name: Send report
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows "Enter a title" under the problem field
- verify: visible(locator="#problem-required-error")
- does:
  - shows "Describe the problem" under the description field
- verify: visible(locator="#report-description-required-error")

### send-the-report

- on: [Send report button](#send-report-button)
- trigger: click
- role: button
- name: Send report
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: fill(locator="#problem-field", value="Fan is loud @signed-in-customer.stamp")
- arrange: fill(locator="#report-description-field", value="The fan spins up during calls.")
- does:
  - opens the new ticket, titled as typed
- verify: visible(locator="ticket-detail.md#ticket-title", text="Fan is loud @signed-in-customer.stamp")
- does:
  - links the ticket to the reported device, listed under "Devices"
- verify: visible(locator="ticket-detail.md#devices-heading")

## Passages

### file-the-fan-report

- from: [Blank](#blank)
- steps:
  - [Send the report](#send-the-report)
- to: [Open for replies](ticket-detail.md#open-for-replies)
