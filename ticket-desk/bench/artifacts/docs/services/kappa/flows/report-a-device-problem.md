---
type: flow
slug: report-a-device-problem
title: Report a device problem
---
# Report a device problem

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To my devices](../gui/screens/home.md#to-my-devices)
  - [To the report form](../gui/screens/devices.md#to-the-report-form)
  - [File the fan report](../gui/screens/report-problem.md#file-the-fan-report)
  - [Back to my devices](../gui/screens/ticket-detail.md#back-to-my-devices)
  - [Devices to my tickets](../gui/screens/devices.md#devices-to-my-tickets)
- fixture: signed-in-customer
- end: the report is a ticket on My tickets
- verify: visible(locator="../gui/screens/ticket-list.md#ticket-card", text="Fan is loud @signed-in-customer.stamp, Received")

The customer opens the Devices tab, taps the first "Report a problem" button, describes the
problem and sends it. The ticket opens with that device under "Devices". Every card's button
has the same label, so the walk cannot pick a named device. Back returns to the devices, and
the Tickets tab lists the new ticket on top.
