---
type: flow
slug: repair-and-retire-a-device
title: Repair and retire a device
---
# Repair and retire a device

A device goes to repair and comes back, and is later retired. The moves follow the
[device lifecycle](../concepts/device-lifecycle.md). Mark repaired sends the device to repair
first, so the one step walks both moves.

- fixture: portal-agent
- fixture: portal-names
- start: an agent may open a device page and read its history
- verify: visible(locator="../gui/screens/asset.md#history-heading")
- steps:
  - [Assets loaded](../gui/screens/assets.md#loaded)
  - [Create asset](../gui/screens/assets.md#create-asset-click)
  - [Device loaded](../gui/screens/asset.md#loaded)
  - [Send to repair, then mark repaired](../gui/screens/asset.md#mark-repaired-click)
  - [Device loaded](../gui/screens/asset.md#loaded)
  - [Retire](../gui/screens/asset.md#retire-click)
  - [Device retired](../gui/screens/asset.md#retired)
- end: the reloaded device page reads Retired
- verify: visible(locator="../gui/screens/asset.md#asset-status", text="Retired")
