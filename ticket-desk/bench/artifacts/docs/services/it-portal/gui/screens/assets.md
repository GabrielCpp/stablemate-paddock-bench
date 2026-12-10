---
type: screen
slug: assets
title: Assets
---
# Assets

The device inventory: every laptop, monitor, phone, peripheral and license the desk tracks,
with its status and who holds it. An agent searches it, narrows it by kind and status, opens a
device, or adds a new one. Each device then lives on its own [device page](asset.md), and the
[device lifecycle](../../concepts/device-lifecycle.md) says which status follows which.

- route: /assets
- requires:
  - [Signed-in agent](../../fixtures/portal-agent.md)
- params:
  - `q` — free text; when set, the list searches instead of filtering
  - `kind` — device kind number, 1 laptop to 5 license
  - `status` — device status number, 1 in stock to 4 retired
- detail: [Device lifecycle](../../concepts/device-lifecycle.md)
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.svelte` @b718c88aaa7e
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.server.ts` @80db2986c97a

## Components

### assets-heading

- role: heading
- name: Assets
- verify: visible(locator="#assets-heading")
- verify: title(equals="Assets")

### search-assets

- role: searchbox
- name: Search assets
- verify: value(locator="#search-assets", equals="")
- keyboard: reachable by Tab, Enter submits the filters
- verify: focusable(locator="#search-assets")

### kind-filter

The filter's kind list, Any kind by default. The form for a new device has a second list named
Kind, out of sight until that form is opened.

- role: combobox
- name: Kind
- verify: value(locator="#kind-filter", equals="")

### status-filter

- role: combobox
- name: Status
- verify: value(locator="#status-filter", equals="")

### apply-filters

- role: button
- name: Apply
- verify: visible(locator="#apply-filters")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#apply-filters")

### tag-column

- role: columnheader
- name: Tag
- verify: visible(locator="#tag-column")

### assets-table

Columns Tag, Kind, Model, Status, Holder and Location, at most 100 rows. Each tag is a link to
its device.

- selector: table.data
- role: none
- name: none
- verify: visible(locator="#assets-table", text="Holder")
- states: absent while no device matches
  - fixture: portal-agent
  - verify: visible(locator="#assets-table", count=1)

### assets-empty

The line the table shows when no device matches.

- selector: p.muted
- role: none
- name: none
- verify: visible(locator="#assets-empty", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until no device matches
  - fixture: portal-agent
  - verify: hidden(locator="#assets-empty")

### add-an-asset

The closed disclosure that holds the form for a new device. Its Kind list offers Laptop,
Monitor, Phone, Peripheral or License, Laptop first. Serial, Location, Purchased, Warranty ends
and Notes may stay empty.

- selector: summary
- role: none
- name: none
- verify: visible(locator="#add-an-asset", text="Add an asset")

### new-tag

- role: textbox
- name: Tag
- verify: hidden(locator="#new-tag")

### new-model

- role: textbox
- name: Model
- verify: hidden(locator="#new-model")

### create-asset

- role: button
- name: Create asset
- verify: hidden(locator="#create-asset")

### form-error

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until a form action refuses
  - fixture: portal-agent
  - verify: hidden(locator="#form-error")

## Interactions

### open-add-form

- on: [add-an-asset](#add-an-asset)
- trigger: click
- role: none
- name: none
- keyboard: Enter or Space on the focused summary
- verify: focusable(locator="#add-an-asset", activates="Enter")
- does: the form opens with an empty Tag box
  - verify: value(locator="#new-tag", equals="")
- does: the form's Create asset button shows
  - verify: visible(locator="#create-asset")
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.svelte` @b718c88aaa7e

### create-asset-click

- on: [create-asset](#create-asset)
- trigger: click
- role: button
- name: Create asset
- fixture: portal-names
- keyboard: Enter in any box of the form submits it
- verify: focusable(locator="#create-asset", activates="Enter")
- when: the form is open and the tag and the model are filled
  - arrange: click(locator="#add-an-asset")
  - arrange: fill(locator="#new-tag", value="@portal-names.tag")
  - arrange: fill(locator="#new-model", value="ThinkPad T14")
- does: the portal creates the device and opens its page, at `/assets/<the new device's id>`
  - verify: url(matches="^/assets/AS-\\d+$")
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.server.ts::actions` @80db2986c97a

### create-with-blank-model

- on: [create-asset](#create-asset)
- trigger: click
- role: button
- name: Create asset
- fixture: portal-names
- keyboard: Enter in any box of the form submits it
- verify: focusable(locator="#create-asset", activates="Enter")
- when: the model holds only spaces
  - arrange: click(locator="#add-an-asset")
  - arrange: fill(locator="#new-tag", value="@portal-names.tag")
  - arrange: fill(locator="#new-model", value="   ")
- extends: [create-asset-click](#create-asset-click)
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="A tag and a model are required.")
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.server.ts::actions` @80db2986c97a

### search-the-new-tag

- on: [apply-filters](#apply-filters)
- trigger: click
- role: button
- name: Apply
- fixture: portal-names
- keyboard: Enter in the search box submits the filters
- verify: focusable(locator="#apply-filters", activates="Enter")
- when: the search box holds a tag no device carries
  - arrange: fill(locator="#search-assets", value="@portal-names.tag")
- does: the list says no device matches
  - verify: visible(locator="#assets-empty", text="No assets match.")
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.server.ts::load` @80db2986c97a

### filter-by-kind

- on: [apply-filters](#apply-filters)
- trigger: click
- role: button
- name: Apply
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#apply-filters", activates="Enter")
- when: Monitor and Retired are chosen
  - arrange: select(locator="#kind-filter", option="Monitor")
  - arrange: select(locator="#status-filter", option="Retired")
- does: the kind and status land in the address
  - verify: url(equals="/assets?q=&kind=2&status=4")
- does: the reloaded page keeps the kind selected
  - verify: value(locator="#kind-filter", equals="2")
- code: `repo://gamma/apps/it-portal/src/routes/assets/+page.server.ts::load` @80db2986c97a

## Screen states

### loaded

- fixture: portal-agent
- shows:
  - [assets-heading](#assets-heading)
  - [search-assets](#search-assets)
  - [apply-filters](#apply-filters)
  - [tag-column](#tag-column)
