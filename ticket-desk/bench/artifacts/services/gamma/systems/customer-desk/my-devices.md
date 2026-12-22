# My Devices

My Devices lists the equipment a customer holds and starts a ticket about one of them.

A customer comes here when a laptop, a screen or a license gives trouble. Agents decide who holds what. This page covers the list and the report.

## Feature

Each card names the device well enough to tell two apart.

```text
model
status       In stock, Assigned, In repair or Retired
tag          the sticker on the device
kind         Laptop, Monitor, Phone, Peripheral or License
location
```

## Contract

The customer reads the list and reports from it.

### `devices`

Shows one card per device the customer holds, each with a button "Report a problem".

For the customer.

#### Failure modes

- When the customer holds none: the page reads "No devices are assigned to you."
- When the device service is down: an error page shows in place of the list.

### `report_problem(device)`

Opens the new [Ticket](ticket.md) form with the device chosen and the category Hardware.

For the customer.

- `device`: the device of the card.

#### Failure modes

- When the address names a device the customer does not hold: the form chooses no device.

## Never knows

My Devices shows what a customer holds and carries one of them to a new ticket. It never knows why a device was assigned. That belongs to the agents.
