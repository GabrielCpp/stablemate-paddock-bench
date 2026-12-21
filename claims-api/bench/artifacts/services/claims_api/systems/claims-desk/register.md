# Register

The register keeps every claim of the desk, one per accident.

A holder files in it and reads back what they filed. An adjuster reads all of it. This page covers filing a claim, reading one, listing them and emptying the desk.

## Contract

Four items work on the register. Each one starts by asking [Caller](caller.md) who the person is.

### `file`

Keeps a new [Claim](claim.md) for the person who sends it.

For the holder.

- `claim`: the four fields the claim page lists.

Returns the claim as kept, with a number no other claim has, such as `cl-1001`. It is still there after the desk restarts.

#### Failure modes

- When the same holder already filed a claim for that policy and that day: the desk answers "Duplicate Claim". The first claim stays as it was, and no second one is kept.

### `open`

Shows one claim.

For the holder and the adjuster.

- `id`: the number of the claim.

Returns the claim as it stands now, with the note of the adjuster once there is one.

#### Failure modes

- When no claim has that number: the desk answers "No Such Claim".

### `list`

Shows the claims the person may open, in the order they were filed.

For the holder and the adjuster.

Returns the holder's own claims, or every claim of the desk for an adjuster. A holder who filed nothing gets an empty list.

### `empty`

Removes every claim of the desk, so an adjuster can start a trial desk again.

For the adjuster.

Returns nothing. Every list is empty after it.

#### Failure modes

- When a holder asks for it: the desk answers "Adjusters Only" and keeps every claim.

## Never knows

The register keeps claims. It never knows why one was approved. That belongs to [Decision](decision.md).
