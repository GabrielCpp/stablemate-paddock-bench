---
type: story
id: BENC-01KYX05KRQ42N45YNQ74MMBMDQ
slug: create-group
status: QA passed
---
# Story: Create a Group

## Context

A person can start a group for a shared cost by giving it a name, so later expenses and
balances have something to attach to. This is a backend-only surface: the group resource is
created and served entirely by the API (`api/`) — there is no existing screen, legacy route, or
OKF book node to cite, since the epic is greenfield (`docs/epics/0001-groups-and-members/epic.md`
notes `surface: missing`, `legacySurface: none`) and `api/pkg/api/openapi.yaml` has no paths yet.
Done means a group can be created via the API with a name, gets back a stable identifier, and
that identifier can be used to look the group up again.

## Acceptance Criteria

- Creating a group with a name succeeds and the response includes a stable identifier for the
  new group.
- The name given at creation is exactly what is stored and returned — no truncation, trimming
  beyond whitespace, or silent modification.
- Fetching a group by the identifier returned at creation returns that same group with its name.
- Creating a group without a name (or with an empty/whitespace-only name) fails with a clear
  client error, not a 500 or panic.
- Fetching a group by an identifier that does not exist fails with a clear not-found response,
  not a 500 or panic.
- Two groups created with the same name each get their own distinct identifier and are tracked
  as separate groups.

<!-- triaged from QA (story create-group, 2026-08-01) -->
- The `createdAt` timestamp returned by `POST /groups` and the `createdAt` timestamp returned by
  a subsequent `GET /groups/{id}` for that same group are byte-for-byte identical strings (same
  offset/zone and the same sub-second precision), not just the same instant under different
  serializations. [triaged: adjacent]

## Implementation Status

- **Status**: QA passed
- **Review**: [docs/specs/create-group/review.md](../../../specs/create-group/review.md) — Approved
- **QA fix**: [docs/specs/create-group/qa.md](../../../specs/create-group/qa.md) — fixed the
  QA-confirmed `createdAt` serialization mismatch (local-offset/nanosecond on create vs.
  UTC/microsecond after Firestore round trip on get) by normalizing `Service.Create`'s timestamp
  to `time.Now().UTC().Truncate(time.Microsecond)`, with a new unit test asserting UTC location
  and microsecond truncation. QA must rerun to evaluate AC 1–6, especially the triaged
  `get-group-round-trip` scenario.
- **Summary**: Implemented `POST /groups` and `GET /groups/{id}` end-to-end following
  `docs/specs/create-group/plan.md`: domain `Group` struct, `group` service package (domain-only
  `Repository` port, `Service.Create`/`Get`, sentinels `ErrValidation`/`ErrNotFound`), a
  from-scratch generic Firestore `Repository[T,E]` engine (`internal/io/db`) plus
  `GroupEntity`/mappings/`NewGroupRepository`, a from-scratch `internal/app/exceptions` package
  (RFC 9457 problem+json), OpenAPI additions regenerated via `make generate`, a
  `GroupsController` with its own narrow `GroupsService` interface, wiring in `server.go` /
  `container.go`, and a real `cmd/server/main.go`.
- **Tests**: Unit tests for the service (`internal/core/services/group/service_test.go`) and
  controller (`internal/app/controllers/groups_test.go`) using mockery-generated mocks
  (`mocks.NewMockRepository`, `mocks.NewMockGroupsService`); one integration test suite
  (`internal/app/server_integration_test.go`, `TestIntegration_GroupEndpoints_...`) exercising the
  real container against a Firestore emulator (skips if `FIRESTORE_EMULATOR_HOST` unset), covering
  create-then-fetch, empty/whitespace name -> 400, missing id -> 404, and distinct-IDs-for-same-name.
- **Verification run**: `make generate`, `make generate-mocks`, `go test -timeout=30s ./...`
  (unit + integration, all green), `golangci-lint run` (clean), `go build ./...` (clean),
  `gofmt -l .` (clean) — all passing on this branch.
- **Local smoke run**: performed against a real `firebase emulators:start --only firestore`
  instance and a real `go run ./cmd/server` process. Proof log with actual boot line and curl
  output for create / fetch / 404 / validation-error saved at
  `docs/specs/create-group/qa/smoke-run.md`. Note: default `PORT` 18080 was occupied in this
  sandbox by an unrelated pre-existing `docker-proxy`, so the smoke run used `PORT=8090` instead
  — a sandbox accommodation only, not an application change.
- **Divergence from plan**: the integration test uses two small helper functions
  (`createGroup`/`getGroup`) shared across subtests instead of a single inline
  `callFunction` per subtest, to avoid duplicating HTTP-call boilerplate across five scenarios;
  each subtest still follows its own arrange/act/assert shape. No other functional divergence
  from `docs/specs/create-group/plan.md`.
- **Required Skill Files Read**: bench-expense-split-go, bench-expense-split-go-architecture,
  bench-expense-split-hexagonal-architecture, bench-expense-split-go-domain-examples,
  bench-expense-split-go-service, bench-expense-split-go-service-examples,
  bench-expense-split-go-repository, bench-expense-split-go-repository-examples,
  bench-expense-split-go-storage, bench-expense-split-go-errors, bench-expense-split-go-openapi,
  bench-expense-split-go-controller, bench-expense-split-go-rest-examples,
  bench-expense-split-go-server, bench-expense-split-go-server-examples,
  bench-expense-split-go-di, bench-expense-split-go-di-examples,
  bench-expense-split-go-testing, bench-expense-split-go-testing-examples,
  bench-expense-split-go-testing-fixtures, bench-expense-split-go-qa,
  bench-expense-split-go-snippets, bench-expense-split-code-structure.
