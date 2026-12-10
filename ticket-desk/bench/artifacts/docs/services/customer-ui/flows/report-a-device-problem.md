---
type: flow
slug: report-a-device-problem
title: Look up my devices
---
# Look up my devices

Dana goes from Home to My devices to find the laptop to report a problem about.

- steps:
  - [Home for Dana](../gui/screens/home.md#dana-loaded)
  - [To my devices](../gui/screens/home.md#to-my-devices)
  - [My devices loaded](../gui/screens/my-devices.md#loaded)
- fixture: signed-in-dana
- end: the page lists Dana's laptop LT-1002 among three devices, each with a report link
- verify: visible(locator="../gui/screens/my-devices.md#device-list", text="ThinkBook 14")
