---
type: story
id: BENC-01KYX0KQZJ1W3B35EVBW6602BA
slug: balance-settlement
status: QA passed
---
# Story: Balance Settlement Endpoint

## Context

Add a settlement endpoint that reports, for every member of a group, whether they are owed
money or owe it, computed from the group's membership and its recorded expenses. This is new
surface — no prior implementation or OKF node exists for it yet (see the epic's `balance-settle`
seed: `surface: missing`). Done means a person can create a group, add members, record expenses
through the existing endpoints, then call the settlement endpoint and get back a per-member
balance that is internally consistent with those expenses.

**Decision:** each expense's amount is split evenly across all current members of the group at
settlement time; a member's balance is the sum of what they paid across all recorded expenses
minus the sum of their even share (amount / member count) of every expense. All computation is
done in integer cents: each expense's amount in cents is divided by the member count using integer
division, and any leftover cents (amount in cents modulo member count) are each assigned one cent
apiece, in the group's member order, starting from the payer.

## Acceptance Criteria

- Calling the settlement endpoint for a group with recorded expenses returns a balance (owed or
  owes, and an amount) for every member of the group.
- The signed balances returned for a group sum to zero.
- A group with members but no recorded expenses returns a zero balance for every member, not an
  error.
- Requesting settlement for a group id that does not exist returns a clear error response, not a
  crash or a 500.
- Starting from an empty group, adding members, recording a mix of expenses across those members,
  and then calling settlement produces balances that match hand-computed expectations for that
  data, computed per the even-split rule above (the end-to-end path: create group → add members →
  record expenses → settle).

## Implementation Status

- **Status**: QA passed
- **Review**: [review.md](../../../../specs/balance-settlement/review.md) — Approved
