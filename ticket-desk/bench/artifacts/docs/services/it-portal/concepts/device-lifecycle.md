---
type: concept
slug: device-lifecycle
title: Device lifecycle
---
# Device lifecycle

The statuses a device moves through, from the [inventory](../gui/screens/assets.md) to the
[device page](../gui/screens/asset.md). The asset service enforces the moves and records each in
the device's history, with the ticket that caused it when one is given.

## Statuses

| status | number | reached by |
| --- | --- | --- |
| In stock | 1 | creating the device, or Return to stock |
| Assigned | 2 | Assign to a holder |
| In repair | 3 | Send to repair |
| Retired | 4 | Retire |

Mark repaired takes a device out of repair. A retired device keeps its page and its history and
offers no act and no editable detail.

## Every act and its answer

| act | refused when | answer |
| --- | --- | --- |
| Create asset | blank tag or model: `A tag and a model are required.` | opens the new device |
| Assign | no holder: `Choose who holds the device.` | `Device assigned.` |
| Return to stock | never by the page | `Device returned to stock.` |
| Send to repair | never by the page | `Device is in repair.` |
| Mark repaired | never by the page | `Device is repaired.` |
| Retire | never by the page | `Device retired.` |
| Save details | never by the page | `Device updated.` |

A new device is a Laptop unless another kind is picked. Its serial, location, purchase date,
warranty end and notes may stay empty.
