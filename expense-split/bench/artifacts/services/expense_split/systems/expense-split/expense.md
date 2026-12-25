# Expense

An expense is one bill that a [Member](member.md) paid for the whole group.

The friends record a bill when it is paid, so nobody has to remember it at the end. This page covers recording a bill and reading the bills of a group.

## Feature

A bill shows who paid what, and for which group.

```text
id            c7d2...   the number of the bill
groupId       3f0c...   the group it belongs to
payerId       91ab...   the member who paid
amountCents   9000
description   Dinner
createdAt     when it was recorded
```

## Contract

Two items work on the bills of a [Group](group.md).

### `record`

Keeps one bill.

For the friend.

- `payerId`: the number of the member who paid.
- `amountCents`: what they paid, in cents, from 1 to 1000000000000.
- `description`: what it was for, kept as typed. It holds at least one letter or digit.

Returns the bill with an `id` of its own.

#### Failure modes

- When fields are missing or wrong: the product names every wrong field at once, and keeps nothing. The friend corrects them and sends the bill again.
- When no group has the number the bill was sent to: the product answers "group not found" and keeps nothing.
- When the payer is no member of that group: the product answers "payer not found" and keeps nothing. A member of another group is refused the same way.

### `bills`

Shows the bills of a group.

For the friend.

Returns every bill of that group, the newest first, and no bill of another group. A group with no bill gives an empty list.

## Never knows

An expense says who paid. It never knows how the bill is split. That belongs to [Settlement](settlement.md).
