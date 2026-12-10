---
type: flow
slug: send-a-device-to-repair
title: Send a device to repair
---
# Send a device to repair

An agent adds a device and sends it to repair. While it is in repair the page offers Mark
repaired in place of Send to repair.

- fixture: portal-agent
- fixture: portal-names
- start: an agent may open a device page and read its history
- verify: visible(locator="../gui/screens/asset.md#history-heading")
- steps:
  - [Assets loaded](../gui/screens/assets.md#loaded)
  - [Create asset](../gui/screens/assets.md#create-asset-click)
  - [Device loaded](../gui/screens/asset.md#loaded)
  - [Send to repair](../gui/screens/asset.md#send-to-repair-click)
  - [Device in repair](../gui/screens/asset.md#in-repair)
- end: the reloaded device page reads In repair
- verify: visible(locator="../gui/screens/asset.md#asset-status", text="In repair")
