---
name: bench-expense-split-go-di-examples
description: "Level 3: Go Dependency Injection Examples. Applies to api/internal/app/container.go,api/internal/app/**/*.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-di-examples/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-di-examples/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Level 3: Go Dependency Injection Examples

Use these examples only when wiring dependencies in the app container.

## Wiring Example: Dependency Injection

`internal/app/container.go`:

```go
package app

import (
    "context"

    "cloud.google.com/go/firestore"
    "go.uber.org/zap"

    "github.com/yourorg/project/internal/app/controllers"
    "github.com/yourorg/project/internal/core/services/profile"
    "github.com/yourorg/project/internal/io/db"
)

type Container struct {
    Settings  *Settings
    Logger    *zap.Logger
    Firestore *firestore.Client
    Server    *Server
}

func NewContainer(ctx context.Context, settings *Settings) (*Container, error) {
    // Logger
    logger, err := zap.NewProduction()
    if err != nil {
        return nil, err
    }

    // Firestore client
    fsClient, err := db.NewFirestoreClient(ctx, settings.FirebaseProjectID, settings.GoogleCredentials)
    if err != nil {
        return nil, err
    }

    // Repository
    profileRepo := db.NewProfileRepository(fsClient)

    // Service
    profileService := profile.NewService(profileRepo, logger)

    // Controller
    profileController := controllers.NewProfileController(profileService)

    // Server
    server := NewServer(profileController)

    return &Container{
        Settings:  settings,
        Logger:    logger,
        Firestore: fsClient,
        Server:    server,
    }, nil
}

func (c *Container) Close() error {
    c.Logger.Sync()
    if c.Firestore != nil {
        return c.Firestore.Close()
    }
    return nil
}
```

---
