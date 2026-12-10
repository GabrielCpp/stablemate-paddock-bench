---
type: story
id: BENC-01KYX0D54HVC36NYC0JJ33WR54
slug: expense-record
status: QA passed
---
# Story: Record an expense against a group

## Context

Add the ability to record that someone paid an amount for a group, with a short description of
what it was for. This is a brand-new backend surface — no expense code exists yet, and there is
no OKF node to cite because nothing has been built (`api/internal/core/domain`,
`services`, `io/db`, and `app/controllers` are empty stubs, and `api/pkg/api/openapi.yaml` has no
expense paths). It builds directly on the group/member domain from `groups-and-members`. Done
means a new endpoint lets a caller record an expense (payer, amount, description) against an
existing group, validated against that group's real member list, exercised against the running
API server as described in the epic's Method section.

## Acceptance Criteria

- Recording an expense with a payer who is a member of the group, an amount, and a description
  against an existing group succeeds and the response reflects the payer, amount, and description
  that were submitted.
- Recording an expense against a group id that does not exist fails with a clear client error
  (4xx), not a 500 or a panic.
- Recording an expense whose payer is not a member of the target group fails with a clear client
  error (4xx), not a 500 or a panic.
- Recording an expense with a missing or invalid amount (e.g. zero, negative, or non-numeric)
  fails with a clear client error, not a 500 or a panic.
- Recording an expense with a missing description fails with a clear client error, not a 500 or a
  panic.
- A person can, end to end against the running API: create a group with members (from the prior
  epic), record an expense for one of those members, and receive confirmation that the expense
  was stored against that group.

## Implementation Status

- **Status**: QA passed
  fresh run (14/14 scenarios, 67/67 assertions — see `qa.md`); a field-accuracy defect in
  `create-expense`'s validation error was found and fixed during re-verification, and the
  code-reuse finding that fix introduced (controller re-deriving invalid fields via duplicated
  predicates) is now resolved per `review.md`'s Resolution section.
- **Review**: [../../../../specs/expense-record/review.md](../../../../specs/expense-record/review.md) — Approved
- **Required Skill Files Read**: `bench-expense-split-go/SKILL.md`,
  `bench-expense-split-go-di/SKILL.md`, `bench-expense-split-go-controller/SKILL.md`,
  `bench-expense-split-go-service/SKILL.md`, `bench-expense-split-go-repository/SKILL.md`,
  `bench-expense-split-go-openapi/SKILL.md`, `bench-expense-split-go-errors/SKILL.md`,
  `bench-expense-split-go-testing/SKILL.md`, `bench-expense-split-go-qa/SKILL.md`
- **Review fix applied**: `expense.Service.Create` now returns a typed `*expense.ValidationError`
  (per-field `Fields map[string]string`) instead of the bare `ErrValidation` sentinel, so
  `createExpense` maps it directly instead of re-deriving invalid fields from the raw request.
  See `review.md`'s Resolution section ("Code-Reuse Finding 1") for detail.
  Verification: `go build ./...`, `go vet ./...`,
  `golangci-lint run ./internal/app/controllers/... ./internal/core/services/expense/...`, and
  `go test ./...` all pass.
- **Close-out re-verification (2026-08-02)**: independently re-ran `go build ./...`, `go vet
  ./...`, `go test -timeout=30s ./...`, and `golangci-lint run` against the current tree — all
  pass, confirming `review.md`'s Resolution section still matches what's on disk (typed
  `*expense.ValidationError{Fields}` in `expense.Service.Create`, `createExpense` passing
  `Fields` through without re-deriving invalid fields). Also smoke-tested the running server
  (`STAGE=local FIRESTORE_EMULATOR_HOST=localhost:8081 go run ./cmd/server`): create-group ->
  add-member -> create-expense succeeded (201, payer/amount/description echoed back); expense
  against a nonexistent group (404), expense with a non-member payer (404), invalid amount
  (400, field-scoped), and missing description (400, field-scoped) all returned clear 4xx
  errors, no panics. Log saved at
  `docs/specs/expense-record/qa/smoke-run-20260802.log`. `review.md`'s `## Verdict` header
  updated from "Needs changes" to "Approved" to match its own Resolution section.
