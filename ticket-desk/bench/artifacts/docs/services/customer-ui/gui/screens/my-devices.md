---
type: screen
slug: my-devices
title: My devices
---
# My devices

The devices and licences assigned to the customer, one card each with the model, the status,
the asset tag, the kind and the location. Each card has a "Report a problem" link that opens
[New ticket](new-ticket.md) for that device, as `/tickets/new?asset=<id>`, where the form starts
with that device and the Hardware category. With no device, the page says "No devices are
assigned to you."

Every card's link carries the same name, "Report a problem", and nothing in it names the device,
so a screen reader's list of links cannot tell them apart.

- route: /devices
- requires:
  - [Signed-in Dana](../../fixtures/signed-in-dana.md)
- params:
  - none
- code: `repo://gamma/apps/customer-ui/src/routes/devices/+page.svelte` @972434b1f471

## Components

### my-devices-heading

- role: heading
- name: My devices
- verify: visible(locator="#my-devices-heading", text="My devices")

### device-list

- selector: main.container
- role: generic
- name: none
- verify: visible(locator="#device-list", text="Office suite seat")
- states: a card shows the model, the status, the tag, the kind and the location of Dana's laptop
  - verify: visible(locator="#device-list", text="LT-1002")
- code: `repo://gamma/apps/customer-ui/src/routes/devices/+page.server.ts::load` @94316bf44eb6
- code: `repo://gamma/packages/common/src/components/AssetCard.svelte` @21f7456575d1
- code: `repo://gamma/packages/common/src/domain.ts::assetKindLabels` @b5087eb472b9
- code: `repo://gamma/packages/protobuf/src/gen/asset/v1/asset_pb.ts::AssetService` @ea18ab0743a4

## Screen states

### loaded

- shows:
  - [My devices heading](#my-devices-heading)
- fixture: signed-in-dana
