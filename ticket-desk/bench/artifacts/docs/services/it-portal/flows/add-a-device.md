---
type: flow
slug: add-a-device
title: Add a device
---
# Add a device

An agent records a new laptop in the inventory and lands on its page.

- fixture: portal-agent
- fixture: portal-names
- start: an agent may open a device page and read its history
- verify: visible(locator="../gui/screens/asset.md#history-heading")
- steps:
  - [Assets loaded](../gui/screens/assets.md#loaded)
  - [Create asset](../gui/screens/assets.md#create-asset-click)
  - [Device loaded](../gui/screens/asset.md#loaded)
- end: the device page shows the new tag and model
- verify: visible(locator="../gui/screens/asset.md#asset-heading", text="@portal-names.tag ThinkPad T14")
