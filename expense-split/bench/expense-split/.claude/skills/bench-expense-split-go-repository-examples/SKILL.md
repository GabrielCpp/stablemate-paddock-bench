---
name: bench-expense-split-go-repository-examples
description: "Level 3: Go Repository Examples. Applies to api/internal/io/db/**/*.go,api/internal/testenv/builders/**/*.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-repository-examples/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-repository-examples/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Level 3: Go Repository Examples

Use these examples only when adding or reviewing Firestore entities, mappers, repositories, and repository-backed fixtures.

## Repository Example: Entity, Mapper, Repository

### Entity Definition

`internal/io/db/entities.go`:

```go
package db

import "time"

type ProfileEntity struct {
    UserID      string    `firestore:"user_id"`
    DisplayName string    `firestore:"display_name"`
    Bio         string    `firestore:"bio"`
    Age         int       `firestore:"age"`
    CreatedAt   time.Time `firestore:"created_at"`
    UpdatedAt   time.Time `firestore:"updated_at"`
}
```

### Mappers

`internal/io/db/mappings.go`:

```go
package db

import (
    "github.com/yourorg/project/internal/core/domain"
)

func ProfileToDomain(id string, entity *ProfileEntity) (domain.Profile, error) {
    return domain.Profile{
        ID:          id,
        UserID:      entity.UserID,
        DisplayName: entity.DisplayName,
        Bio:         entity.Bio,
        Age:         entity.Age,
        CreatedAt:   entity.CreatedAt,
        UpdatedAt:   entity.UpdatedAt,
    }, nil
}

func ProfileToEntity(profile domain.Profile) (string, *ProfileEntity, error) {
    return profile.ID, &ProfileEntity{
        UserID:      profile.UserID,
        DisplayName: profile.DisplayName,
        Bio:         profile.Bio,
        Age:         profile.Age,
        CreatedAt:   profile.CreatedAt,
        UpdatedAt:   profile.UpdatedAt,
    }, nil
}
```

### Repository Instance

`internal/io/db/profile_repository.go`:

```go
package db

import (
    "cloud.google.com/go/firestore"
    "github.com/yourorg/project/internal/core/domain"
)

func NewProfileRepository(client *firestore.Client) *Repository[domain.Profile, ProfileEntity] {
    return NewRepository[domain.Profile, ProfileEntity](
        client,
        "profiles",
        ProfileToDomain,
        ProfileToEntity,
    )
}
```

---
