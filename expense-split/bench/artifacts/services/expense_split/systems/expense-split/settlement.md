# Settlement

A settlement says what each member of a group owes or is owed.

The friends ask for it at the end of a trip, or on any day before that. It is worked out again at each request, from every bill recorded so far. This page covers how a bill is split and how a balance reads.

## Feature

A balance shows one member and one amount.

```text
memberId      91ab...   whose balance it is
groupId       3f0c...   the group
amountCents   6000
owed          true      the others owe this member
```

## Contract

One item gives the balances.

### `settle`

Splits every [Expense](expense.md) of a [Group](group.md) between all its members, in equal parts.

For the friend.

Returns one balance per [Member](member.md), in the order they joined. Each one has three parts to read:

- `memberId`: whose balance it is.
- `amountCents`: how much, in cents, never below zero.
- `owed`: true when the others owe the member this money, false when the member owes it. It is true for a member with an amount of 0, who is even.

A bill that doesn't divide evenly leaves a few cents. The payer takes the first of them, then the members who joined after the payer take one each, and after the last member it goes on with the first. A member who joins late shares every bill of the group, the earlier ones too. A group with no bill gives each member 0, and a group with no member gives an empty list.

## Never knows

A settlement says who owes money. It never knows who pays whom, or whether they did. That belongs to the friends.
