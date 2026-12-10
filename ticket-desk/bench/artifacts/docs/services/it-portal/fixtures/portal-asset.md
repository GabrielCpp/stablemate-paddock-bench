---
type: fixture
slug: portal-asset
title: Fresh device
---
# Fresh device

A laptop nobody holds, in stock, added for this scenario alone, with the browser signed in as
Alex. [The record script](../ops/open-ticket.mjs) signs Alex in at the identity provider the
way a browser does and calls `asset.v1.AssetService/CreateAsset` with the tag `QA-<stamp>` and
the model `ThinkPad T14`, the way the inventory's Create asset does. It then opens a fresh
ticket as Casey and links the device to it, the way the ticket page's Link does. That ticket is
the newest in the queue, so a walk reaches the device from the queue through the ticket.

- provides:
  - id — the new device's id
    - from: [open-asset](#open-asset)
    - read: id
  - tag — the new device's tag, `QA-<stamp>`
    - from: [open-asset](#open-asset)
    - read: tag
- needs:
  - [Signed-in agent](portal-agent.md)
- lifetime: scenario

## Steps

### open-asset

- kind: seed
- run: PATH="$HOME/.cache/it-portal-book/node/bin:$PATH" node docs/services/it-portal/ops/open-ticket.mjs asset
