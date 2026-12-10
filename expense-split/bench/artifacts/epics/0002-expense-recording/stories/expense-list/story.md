---
type: story
id: BENC-01KYX0D5FR0Z0FWH31XRVF3QT0
slug: expense-list
status: Not started
---
# Story: List a group's expenses newest-first

## Dependencies

(none)

## Context

Add a way to see every expense recorded against a group, newest first, with who paid and how
much. This is a brand-new backend surface — no expense code or OKF node exists to cite yet
(`api/internal/core/domain`, `services`, `io/db`, and `app/controllers` are empty stubs, and
`api/pkg/api/openapi.yaml` has no expense paths); it reuses the read model that `expense-record`
writes. Done means a new endpoint returns a group's expenses ordered newest-first, exercised
against the running API server as described in the epic's Method section: create a group with
members, record expenses via `expense-record`'s endpoint, and confirm the list reflects them.

## Acceptance Criteria

- Listing an existing group's expenses returns every expense recorded against it, each showing
  the payer and the amount.
- Expenses are returned newest first (most recently recorded expense appears first).
- A newly recorded expense appears in the list immediately after being recorded, with no
  stale/caching gap.
- Listing a group that has no expenses recorded yet returns an empty list, not an error.
- Listing a group id that does not exist fails with a clear client error (4xx), not a 500 or a
  panic.
- A person can, end to end against the running API: create a group with members, record two or
  more expenses for that group, and see the list reflect all of them, newest first, each with the
  correct payer and amount.

## Implementation Status

- **Status**: Not started
