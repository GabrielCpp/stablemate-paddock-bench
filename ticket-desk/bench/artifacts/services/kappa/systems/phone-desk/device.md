# Device

The Device is a piece of company equipment the customer holds.

A customer looks here to see what is assigned to them and until when it is under warranty. When one is broken they report it in two fields. This page covers the list and the report.

## Contract

The customer reads the list and reports a problem.

### `list_devices`

Shows the customer's devices under **My devices**.

For the customer.

Returns one card per device with its model, tag, kind, location and warranty date. A customer with none is told no devices are assigned.

#### Failure modes

- When the list cannot be loaded: it says it could not load, with the reason and a **Retry** button.

### `report_problem(device, title, description)`

Files a ticket about one device.

For the customer.

- `device`: the card whose button was tapped.
- `title`: what is wrong, 1 to 120 characters.
- `description`: more about it. It may not be empty.

Returns a line that says the report was sent, and the new [ticket](ticket.md) with the device listed on it.

#### Failure modes

- When a field is missing: nothing is sent and the field says what to fix.
- When the report cannot be sent: the words stay on screen and the customer is told something went wrong.

## Lexicon


## Never knows

The Device says what the customer holds and passes on what is wrong. It never knows how it gets repaired. That belongs to IT support.
