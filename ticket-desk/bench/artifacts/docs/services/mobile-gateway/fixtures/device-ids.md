---
type: fixture
slug: device-ids
title: Device id lists
---
# Device id lists

Three lists of device ids, as a ticket form sends them, for claims about the devices a ticket
links. The step only prints them. It changes nothing. AS-1 is LT-1001, the laptop Casey holds.
AS-2 is LT-1002, the laptop Dana holds. No device has the id AS-404.

- provides:
  - held — a list holding the id of a device Casey holds
    - from: [print](#print)
    - read: held
  - foreign — a list holding the id of a device Dana holds
    - from: [print](#print)
    - read: foreign
  - unknown — a list holding an id no device has
    - from: [print](#print)
    - read: unknown

## Steps

### print

- kind: run
- run: printf '{"held":["AS-1"],"foreign":["AS-2"],"unknown":["AS-404"]}'
