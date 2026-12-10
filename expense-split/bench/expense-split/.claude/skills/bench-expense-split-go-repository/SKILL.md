---
name: bench-expense-split-go-repository
description: "Go Backend — Repository & Firestore. Applies to api/internal/io/db/**/*.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-repository/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-repository/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Go Backend — Repository & Firestore

## Generic Repository

All Firestore access goes through `db.Repository[T, E]` in `internal/io/db/repository.go`. `T` is the domain type (from `internal/core/domain/`); `E` is the Firestore entity struct (from `internal/io/db/entities.go`).

```go
// internal/io/db/repository.go
type Repository[T any, E any] struct {
    client     *firestore.Client
    collection string
    toDomain   ToDomain[T, E]   // func(id string, src *E) (T, error)
    toEntity   ToEntity[T, E]   // func(obj T) (id string, entity *E, err error)
}
```

**Never** call the Firestore SDK directly from `internal/core/`. **Never** bypass `Repository` to write ad-hoc queries from a service.

## Entity structs

Entity structs live in `internal/io/db/entities.go`. They carry `firestore:"field_name"` tags and are the only types that touch the Firestore wire format. Domain types have no such tags.

```go
// internal/io/db/entities.go
type MatchDoc struct {
    UserIDs            []string  `firestore:"user_ids"`
    Status             string    `firestore:"status"`
    CreatedAt          time.Time `firestore:"created_at"`
    ArchivedAt         time.Time `firestore:"archived_at,omitempty"`
}
```

**Never** put `firestore:` tags on domain types in `internal/core/domain/`.
**Never** put business fields directly on a domain type that belong to the persistence representation.

## Named constructors

Each domain entity has a named constructor that wraps `db.NewRepository` with the appropriate mapping functions. The constructor is the only public surface for that repository.

```go
// internal/io/db/profile_repository.go (example)
func NewProfileRepository(client *firestore.Client) *db.Repository[domain.Profile, ProfileEntity] {
    return db.NewRepository(client, "profiles", profileToDomain, profileToEntity)
}

func profileToDomain(id string, src *ProfileEntity) (domain.Profile, error) { ... }
func profileToEntity(p domain.Profile) (string, *ProfileEntity, error) { ... }
```

**Never** call `db.NewRepository` directly from `container.go` or any other file — always go through the named constructor.

## Key operations

| Method | Use when |
|---|---|
| `Get(ctx, id)` | Fetch by ID; returns `db.ErrNotFound` if missing |
| `TryGet(ctx, id)` | Fetch by ID; returns `nil, nil` if missing |
| `Set(ctx, entity)` | Create or overwrite by ID |
| `Update(ctx, id, map)` | Partial field update |
| `FindOneBy(ctx, queryFn)` | First match of a query |
| `TryFindOneBy(ctx, queryFn)` | First match or nil |
| `Filter(ctx, filter, opts)` | Paginated query with cursor |
| `DeleteBy(ctx, queryFn)` | Batch-delete matching documents |
| `Transaction(ctx, fn)` | Atomic multi-document operation |

Always check `errors.Is(err, db.ErrNotFound)` when handling not-found cases from `Get` and `FindOneBy`.

## Schema evolution (Firestore is schema-less)

Adding a new field:
- Add it to the entity struct with `omitempty` so existing documents without the field are read safely.
- Add it to the domain type.
- Update `toDomain` and `toEntity`.
- **Never** delete or rename a Firestore field without confirming all existing documents have been migrated.

## Test fixtures — Builder pattern

Integration tests must not write raw `map[string]interface{}` to Firestore. Use a typed builder instead.

Each domain entity that appears in tests has a builder in `internal/testenv/builders/`. Builders follow the fluent pattern: each `With*` method returns `*Self`, `Build()` returns the domain type, and there is a package-level factory function.

```go
// internal/testenv/builders/profile_builder.go
package builders

import (
    "time"
    "github.com/yourorg/project/api/internal/core/domain"
)

type ProfileBuilder struct {
    data domain.Profile
}

func AProfile() *ProfileBuilder {
    return &ProfileBuilder{
        data: domain.Profile{
            UserID:      "user-test-" + randSuffix(),
            DisplayName: "Test User",
            CreatedAt:   time.Now(),
            UpdatedAt:   time.Now(),
        },
    }
}

func (b *ProfileBuilder) WithUserID(id string) *ProfileBuilder {
    b.data.UserID = id
    return b
}

func (b *ProfileBuilder) WithDisplayName(name string) *ProfileBuilder {
    b.data.DisplayName = name
    return b
}

func (b *ProfileBuilder) WithPhotos(photos []domain.Photo) *ProfileBuilder {
    b.data.Photos = photos
    return b
}

func (b *ProfileBuilder) Build() domain.Profile {
    return b.data
}

func (b *ProfileBuilder) Clone() *ProfileBuilder {
    copy := *b
    return &copy
}
```

Persist a builder result via the repository in the test, not via raw Firestore writes:

```go
// in a test
profile := builders.AProfile().WithUserID("user-123").Build()
require.NoError(t, ts.Container.ProfileRepo.Set(ts.Context, profile))
```

**Never** write `ts.Container.Firestore.Collection("profiles").Doc(id).Set(ctx, map[string]interface{}{...})` in new tests.
**Never** build test data with a mix of raw maps and builders.

## Scope boundaries

This file covers the Repository generic, entity structs, named constructors, query operations, schema evolution, and the test builder convention. It does **not** cover wiring repositories into services — see [`../bench-expense-split-go-di/SKILL.md`](../bench-expense-split-go-di/SKILL.md).
