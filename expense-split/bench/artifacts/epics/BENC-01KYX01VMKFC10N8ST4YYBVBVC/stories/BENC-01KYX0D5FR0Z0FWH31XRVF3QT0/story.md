---
type: story
id: BENC-01KYX0D5FR0Z0FWH31XRVF3QT0
slug: expense-list
status: Not started
services: [api]
---
# Story: List a group's expenses newest-first

## Dependencies

(none)

## Fixtures

(none)

## Context

A group can record who paid for what, and nobody can read it back. This story adds the read: every
expense recorded against a group, newest first, with who paid and how much. A person who has just
recorded an expense sees it at the top of the list on the next call.

## Acceptance Criteria

- `GET /groups/{groupId}/expenses` answers `200` with every expense recorded against the group,
  each with its payer, its amount in cents and its description.
- The most recently recorded expense comes first.
- An expense recorded a moment ago is in the next list.
- A group with no expense answers `200` with an empty list.
- An expense of another group is never in the list.
- A group id that does not exist answers `404`, in the problem shape the other calls use.

## Non-Functional Acceptance Criteria

(none)

## Technical Notes

- `api/pkg/api/openapi.yaml` is the contract, and `make generate` in `api/` writes the server from it.

## Implementation Status

- **Status**: Not started
