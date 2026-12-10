# Go Repository Examples

A worked entity, mapper, repository, and repository-backed fixture. Rules live in [`../SKILL.md`](../SKILL.md); load this only when adding or reviewing Firestore persistence.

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

