# Claim

A claim is one accident a holder asks money for.

A holder writes it once. An adjuster reads it as the holder wrote it. This page covers what a claim holds, how it changes and which fields are refused.

## Feature

The desk shows a claim with the same names everywhere: when it is filed, listed, opened and decided.

```text
id              cl-1001
policy_number   POL-7
holder_uid      who filed it
incident_date   2026-03-14
amount_cents    125000
description     A branch fell on the car.
status          Submitted
version         1
decision_note   only once an adjuster wrote one
```

## Lifecycle

A claim starts as submitted. Each verdict adds one to its version.

```mermaid
stateDiagram-v2
    [*] --> Submitted: filed
    Submitted --> Approved: approved
    Submitted --> Denied: denied
    Approved --> Denied: decided again
    Denied --> Approved: decided again
```

## Lexicon

- **Submitted**: the claim is filed and no adjuster answered it.
- **Approved**: an adjuster said yes to the claim.
- **Denied**: an adjuster said no to the claim.

## Contract

One item turns what the holder typed into a claim.

### `check_fields`

Checks what a holder sends before anything is kept.

For the holder.

- `policy_number`: the policy the accident falls under. It holds at least one letter or digit.
- `incident_date`: the day of the accident, written as year, month and day, such as `2026-03-14`.
- `amount_cents`: the money asked for, in cents, above zero.
- `description`: what happened, in the holder's words. It holds at least one letter or digit.

Returns a claim with the status `Submitted` and the version 1.

#### Failure modes

- When fields are missing or wrong: the desk names every wrong field at once, with one sentence each, and keeps nothing. The holder corrects them and sends the claim again.

## Never knows

A claim says what the holder told. It never knows who may read it. That belongs to [Caller](caller.md).
