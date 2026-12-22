# Device Record

A Device Record says which device the company owns, who holds it, where it is and what happened.

An agent reads the inventory under "Assets" and opens one device by its tag. The record moves through "In stock", "Assigned", "In repair" and "Retired". This page covers finding, adding, changing and ending a device.

## Feature

The list filters by kind and status, and a record shows its actions beside its history.

The list shows tag, kind, model, status, holder and location, sorted by tag, at most 100 rows. A record shows serial, location, holder and end of warranty. Its "History" table names each change, who made it and the ticket. A "Retired" device offers no action.

A record and its changes hold these values.

```text
words      part of a tag, serial or model
tag        the label on the device
kind       the sort of device
model      the make and name
status     where the device stands
serial     the number of the maker
location   where the device is
purchased  the day it was bought
warranty   the day the warranty ends
notes      free text
person     who holds it
ticket     the ticket of a repair
fields     the values an agent corrects
reason     why a device is retired
```

## Contract

Each change shows a short message and adds lines to the history of the device.

### `find_device`

Finds devices by tag, serial or model, so an agent reaches the right record.

For the agent.

- `words`: part of a tag or serial, or the start of a model.
- `kind`, `status`: one value, or any.

Returns the matching devices. With none, it reads "No assets match."

#### Failure modes

- When the list cannot be read: an error page shows a number and the reason.

### `add_device`

Puts a new device in the inventory, so it can be handed out.

For the agent.

- `tag`, `model`: both required.
- `kind`: "Laptop", "Monitor", "Phone", "Peripheral" or "License", laptop by default.
- `serial`, `location`, `purchased`, `warranty`, `notes`: optional.

Returns the page of the new device, "In stock".

#### Failure modes

- When the tag or model is blank: nothing is made, and the page asks for both.
- When the tag is taken: the page reads "an asset with tag" followed by the tag and "already exists".

### `hand_out`

Records who holds a device, or takes it back.

For the agent.

- `person`: typed under "Holder", with agents offered as you type.

Returns "Device assigned." or, after "Return to stock", "Device returned to stock."

#### Failure modes

- When no person is typed: the page reads "Choose who holds the device."
- When the device is in repair: the change is refused with the reason.

### `repair`

Sends a device to repair and brings it back.

For the agent.

- `ticket`: the ticket the repair belongs to, which may be left empty.

Returns "Device is in repair." or "Device is repaired." A repaired device returns to "Assigned" if it has a holder, else "In stock".

#### Failure modes

- When the device is retired or already in repair: the change is refused with the reason.

### `edit_details`

Corrects model, serial, location, end of warranty and notes.

For the agent.

- `fields`: the new values. A field cleared is saved empty.

Returns "Device updated." and the new values.

#### Failure modes

- When the record changed in between: the page shows the refusal, and the agent saves again.

### `retire`

Ends the life of a device and clears its holder.

For the agent.

- `reason`: why it ends, kept with the notes already there.

Returns "Device retired." The status reads "Retired" and the actions are gone.

#### Failure modes

- When the device is already retired: no action is offered.

## Never knows

A Device Record keeps what happened to one device. It never knows why the device failed. That belongs to the ticket it names.
