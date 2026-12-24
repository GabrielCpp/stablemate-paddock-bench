---
type: story
id: BENC-01KYX0KQZJ1W3B35EVBW6602BA
slug: balance-settlement
status: QA passed
services:
- api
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

- **Status**: QA passed

Built in `expense_split`, commits `96c0abd` and `c0851d1`. Ran in `api/`: `make generate`,
`make generate-mocks`, `go build ./...`, `go vet ./internal/...`, `golangci-lint run` (0 issues),
the settlement and controller package tests, and the `internal/app` tests against the Firestore
emulator. All passed. The book was not played.

A second build turn held four review cases, commits `582f918`, `a2e9425` and `ab4cd53`, with the
decisions in `b5cb7e0` of the book. Ran in `api/`: `make generate`, `go build ./...`,
`go vet ./internal/...`, `golangci-lint run` (0 issues), the `internal/core`, controller and
`internal/app` tests, the last against the Firestore emulator, and `ostler book check` (0 broken).
All passed. The book was not played.

A third build turn held the review case on `.gitignore`, commit `05fbe56`. The run had committed
its own installed agent tooling under this story in `335fdde`, and `05fbe56` takes all 55 of those
files back to `b503ebf` and adds a test of the ignore rules in `api/internal/testenv`. Ran: that
test (red before, green after), the case's shell loop, `gofmt -l .`, `go build ./...`,
`go vet ./internal/...`, `golangci-lint run` (0 issues) and `go test ./...` against the Firestore
emulator. All passed. The book was not played.

The run's test gate then failed on the new ignore test. The run's repository checks install the
agent tooling again, and farrier drops the six rules from the root `.gitignore`. Commit `d3ce2fe`
puts them in `.agents/.gitignore`, which farrier does not rewrite. Ran: the test (red before,
green after), the same test in a fresh clone after `farrier install`, `farrier checks all --since
b503ebf` (nothing refused) and the case's shell loop. The reinstalled files stay staged for the
run.
