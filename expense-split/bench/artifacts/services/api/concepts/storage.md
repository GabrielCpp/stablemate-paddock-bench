---
type: concept
slug: storage
title: Firestore storage engine
---
# Firestore storage engine

The `io/db` package is a generic, reusable Firestore CRUD engine: `Repository[T, E]` maps a
domain type `T` to a Firestore entity type `E` via a pair of caller-supplied conversion
functions, so a new feature adds a small entity + mapping + named constructor instead of a new
repository implementation. `io/storage` is a sibling package reserved for other external I/O
clients (e.g. Firebase Storage); it holds no code yet beyond its package doc.

- code: `api/internal/io/db/doc.go`, `api/internal/io/storage/doc.go`, `api/internal/io/db/repository.go::Repository`, `api/internal/io/db/repository.go::NewRepository`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

## Reading and writing

- `Get(ctx, id)` fetches the document at `id` from the bound collection, decodes it into the
  entity type `E`, and converts it to the domain type `T` via the constructor's `toDomain`
  function; a missing document returns the package sentinel `ErrNotFound` (mapped by callers,
  e.g. the [group](group.md) service, to their own domain-level not-found error).
- `Set(ctx, obj)` converts `obj` to its entity representation and document ID via `toEntity`,
  then creates-or-overwrites that document.
- `List(ctx, queryFn)` runs the caller-supplied `queryFn` (a `*firestore.CollectionRef ->
  firestore.Query` filter, e.g. a `Where` clause) against the bound collection, decodes every
  matching document into the entity type `E`, and converts each to the domain type `T`; an
  empty result set returns an empty, non-nil slice and no error. Used by
  [`MemberRepository.ListByGroup`](#the-member-binding) and
  [`ExpenseRepository.ListByGroup`](#the-expense-binding) to back
  [settlement](settlement.md).
- code: `api/internal/io/db/repository.go::(*Repository).Get`, `api/internal/io/db/repository.go::(*Repository).Set`, `api/internal/io/db/repository.go::(*Repository).List`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

## The group binding

- `GroupEntity` is the Firestore document shape for a [group](group.md): `Name`, `CreatedAt`,
  `UpdatedAt` (the document id is the Firestore document key, not a field). `GroupToDomain` /
  `GroupToEntity` convert between it and `domain.Group`. `NewGroupRepository` binds the generic
  engine to the `groups` collection with those two conversion functions.
- code: `api/internal/io/db/entities.go::GroupEntity`, `api/internal/io/db/mappings.go::GroupToDomain`, `api/internal/io/db/mappings.go::GroupToEntity`, `api/internal/io/db/group_repository.go::NewGroupRepository`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

## The member binding

- `MemberEntity` is the Firestore document shape for a [member](member.md): `GroupID`, `Name`,
  `CreatedAt`, `UpdatedAt` (the document id is the Firestore document key, not a field).
  `MemberToDomain` / `MemberToEntity` convert between it and `domain.Member`.
  `NewMemberRepository` builds a `MemberRepository` — a generic `Repository[domain.Member,
  MemberEntity]` embedded in a member-specific wrapper — bound to the `members` collection with
  those two conversion functions. `MemberRepository.ListByGroup(ctx, groupId)` layers a
  `group_id ==` filter on top of `List` to return every member of a group; used by
  [settlement](settlement.md).
- code: `api/internal/io/db/entities.go::MemberEntity`, `api/internal/io/db/mappings.go::MemberToDomain`, `api/internal/io/db/mappings.go::MemberToEntity`, `api/internal/io/db/member_repository.go::MemberRepository`, `api/internal/io/db/member_repository.go::NewMemberRepository`, `api/internal/io/db/member_repository.go::(*MemberRepository).ListByGroup`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_ExpenseRecording_ShouldHandleEndToEndScenarios`

## The expense binding

- `ExpenseEntity` is the Firestore document shape for an [expense](expense.md): `GroupID`,
  `PayerID`, `AmountCents`, `Description`, `CreatedAt`, `UpdatedAt` (the document id is the
  Firestore document key, not a field). `ExpenseToDomain` / `ExpenseToEntity` convert between
  it and `domain.Expense`. `NewExpenseRepository` builds an `ExpenseRepository` — a generic
  `Repository[domain.Expense, ExpenseEntity]` embedded in an expense-specific wrapper — bound to
  the `expenses` collection with those two conversion functions.
  `ExpenseRepository.ListByGroup(ctx, groupId)` layers a `group_id ==` filter on top of `List`
  to return every expense recorded against a group; used by [settlement](settlement.md).
- code: `api/internal/io/db/entities.go::ExpenseEntity`, `api/internal/io/db/mappings.go::ExpenseToDomain`, `api/internal/io/db/mappings.go::ExpenseToEntity`, `api/internal/io/db/expense_repository.go::ExpenseRepository`, `api/internal/io/db/expense_repository.go::NewExpenseRepository`, `api/internal/io/db/expense_repository.go::(*ExpenseRepository).ListByGroup`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_ExpenseRecording_ShouldHandleEndToEndScenarios`

## Firestore project configuration

- `firebase.json` points the Firebase CLI at `firestore.rules` and configures the local
  Firestore emulator (port `8081`), used by integration tests and local smoke runs. The
  security rules currently restrict all `groups/{groupId}` document reads/writes to
  authenticated requests (`request.auth != null`) — the API talks to Firestore server-side with
  the Admin SDK, which bypasses these rules; they gate any direct client SDK access.
- code: `firebase.json`, `firestore.rules`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`
