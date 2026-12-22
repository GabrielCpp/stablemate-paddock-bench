---
type: story
id: BENC-01KYX0KQZJ1W3B35EVBW6602BA
slug: balance-settlement
status: Not started
services: [api]
---
# Story: Say who is owed and who owes

## Dependencies

(none)

## Fixtures

(none)

## Context

A group records its expenses so that its members can settle up, and today they do the sum by hand.
This story adds the answer: for every member, whether they are owed money or owe it, and how much.

Each expense is split evenly across all the members the group has when the question is asked. A
member's balance is what they paid across all expenses, less their share of every expense. All of it
is whole cents. The amount is divided by the number of members, and each leftover cent goes to one
member's share: the payer first, then the others in the order the group lists its members.

## Acceptance Criteria

- `GET /groups/{groupId}/settlement` answers `200` with one balance for every member of the group,
  with the member's id and a signed amount in cents. A positive amount is owed to the member, and a
  negative one is owed by them.
- The amounts of a group always add up to zero.
- An amount that does not divide evenly gives its leftover cents by the rule above, so 100 cents paid
  by one of three members leaves that member at 66 and the two others at -33.
- A group with members and no expense answers `200` with a zero for every member.
- A group with no member answers `200` with an empty list.
- A group id that does not exist answers `404`, in the problem shape the other calls use.

## Non-Functional Acceptance Criteria

(none)

## Technical Notes

- `api/pkg/api/openapi.yaml` is the contract, and `make generate` in `api/` writes the server from it.

## Implementation Status

- **Status**: Not started
