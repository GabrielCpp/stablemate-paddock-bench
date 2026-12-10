---
type: flow
slug: move-a-device
title: Record where a device is
---
# Record where a device is

An agent adds a device and then records the desk it sits at.

- fixture: portal-agent
- fixture: portal-names
- start: an agent may open a device page and read its history
- verify: visible(locator="../gui/screens/asset.md#history-heading")
- steps:
  - [Assets loaded](../gui/screens/assets.md#loaded)
  - [Create asset](../gui/screens/assets.md#create-asset-click)
  - [Device loaded](../gui/screens/asset.md#loaded)
  - [Save details](../gui/screens/asset.md#save-details-click)
  - [Device loaded](../gui/screens/asset.md#loaded)
- end: the reloaded device page reads the new location
- verify: visible(locator="../gui/screens/asset.md#asset-strip", text="Location Desk 4.12")
