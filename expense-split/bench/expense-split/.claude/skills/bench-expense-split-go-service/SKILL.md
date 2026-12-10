---
name: bench-expense-split-go-service
description: "Level 2: Service Pattern. Applies to api/**/*.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-service/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-service/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Level 2: Service Pattern

**Reference this when implementing business logic.**

---

## Service Responsibilities

A service contains **pure business logic**:

- Domain rules and validation
- Orchestration of repositories
- State transformations
- Authorization checks (based on domain rules)

**Services do NOT**:

- Parse HTTP requests
- Return HTTP status codes
- Directly access Firestore (use repositories)
- Know about HTTP concerns (headers, cookies, etc.)

---

## Anatomy of a Service

```go
package profile

import (
    "context"
    "errors"
    "time"
    "go.uber.org/zap"
    "github.com/yourorg/project/internal/core/domain"
)

// Domain errors (not HTTP errors)
var (
    ErrNotFound      = errors.New("profile not found")
    ErrAlreadyExists = errors.New("profile already exists")
    ErrValidation    = errors.New("validation failed")
)

// Repository interface (service depends on abstraction, not concrete impl)
type Repository interface {
    Get(ctx context.Context, id string) (*domain.Profile, error)
    Set(ctx context.Context, profile domain.Profile) error
    FindOneBy(ctx context.Context, queryFn func(*firestore.CollectionRef) firestore.Query) (*domain.Profile, error)
}

// Service struct
type Service struct {
    repo   Repository
    logger *zap.Logger
}

// Constructor (receives dependencies via DI)
func NewService(repo Repository, logger *zap.Logger) *Service {
    return &Service{
        repo:   repo,
        logger: logger,
    }
}

// Business logic method
// ALWAYS: context.Context as first parameter
// RETURNS: Domain models and domain errors
func (s *Service) GetByUserID(ctx context.Context, userID string) (*domain.Profile, error) {
    s.logger.Info("getting profile",
        zap.String("userID", userID),
    )

    // 1. Input validation
    if userID == "" {
        return nil, ErrValidation
    }

    // 2. Repository query
    profile, err := s.repo.FindOneBy(ctx, func(col *firestore.CollectionRef) firestore.Query {
        return col.Where("user_id", "==", userID).Limit(1)
    })
    if err != nil {
        s.logger.Error("failed to get profile",
            zap.String("userID", userID),
            zap.Error(err),
        )
        return nil, ErrNotFound
    }

    // 3. Business logic (if needed)
    // Example: Enrich profile with computed fields
    // profile.IsComplete = s.checkCompletion(profile)

    return profile, nil
}
```

---

## Common Service Patterns

### Create Operation

```go
type CreateInput struct {
    UserID      string
    DisplayName string
    Age         int
}

func (s *Service) Create(ctx context.Context, input CreateInput) (*domain.Profile, error) {
    // 1. Validate input (domain rules)
    if input.UserID == "" {
        return nil, ErrValidation
    }
    if input.Age < 18 {
        return nil, errors.New("must be 18 or older")
    }
    if len(input.DisplayName) < 2 {
        return nil, errors.New("display name too short")
    }

    // 2. Check for existing profile
    existing, err := s.repo.FindOneBy(ctx, func(col *firestore.CollectionRef) firestore.Query {
        return col.Where("user_id", "==", input.UserID).Limit(1)
    })
    if err == nil && existing != nil {
        return nil, ErrAlreadyExists
    }

    // 3. Create domain model
    now := time.Now()
    profile := domain.Profile{
        ID:          generateID(),  // Business ID generation
        UserID:      input.UserID,
        DisplayName: input.DisplayName,
        Age:         input.Age,
        CreatedAt:   now,
        UpdatedAt:   now,
    }

    // 4. Persist
    if err := s.repo.Set(ctx, profile); err != nil {
        s.logger.Error("failed to create profile",
            zap.String("userID", input.UserID),
            zap.Error(err),
        )
        return nil, err
    }

    s.logger.Info("profile created",
        zap.String("profileID", profile.ID),
        zap.String("userID", input.UserID),
    )

    return &profile, nil
}
```

### Update Operation

```go
type UpdateInput struct {
    DisplayName string
    Bio         string
    Age         int
}

func (s *Service) Update(ctx context.Context, userID string, input UpdateInput) (*domain.Profile, error) {
    // 1. Get existing profile
    profile, err := s.GetByUserID(ctx, userID)
    if err != nil {
        return nil, err
    }

    // 2. Validate changes
    if input.Age > 0 && input.Age < 18 {
        return nil, errors.New("must be 18 or older")
    }

    // 3. Apply changes (only update non-zero values)
    if input.DisplayName != "" {
        profile.DisplayName = input.DisplayName
    }
    if input.Bio != "" {
        profile.Bio = input.Bio
    }
    if input.Age > 0 {
        profile.Age = input.Age
    }

    // 4. Update timestamp
    profile.UpdatedAt = time.Now()

    // 5. Persist
    if err := s.repo.Set(ctx, *profile); err != nil {
        s.logger.Error("failed to update profile",
            zap.String("profileID", profile.ID),
            zap.Error(err),
        )
        return nil, err
    }

    return profile, nil
}
```

### Delete/Archive Operation

```go
func (s *Service) Archive(ctx context.Context, userID string) error {
    profile, err := s.GetByUserID(ctx, userID)
    if err != nil {
        return err
    }

    // Business rule: Can't archive incomplete profiles
    if !s.isComplete(profile) {
        return errors.New("cannot archive incomplete profile")
    }

    profile.ArchivedAt = time.Now()
    profile.UpdatedAt = time.Now()

    if err := s.repo.Set(ctx, *profile); err != nil {
        s.logger.Error("failed to archive profile",
            zap.String("profileID", profile.ID),
            zap.Error(err),
        )
        return err
    }

    return nil
}
```

### List/Query Operations

```go
type ListOptions struct {
    Limit int
    Status string
}

func (s *Service) ListMatches(ctx context.Context, userID string, opts ListOptions) ([]domain.Match, error) {
    if userID == "" {
        return nil, ErrValidation
    }

    // Default limit
    if opts.Limit <= 0 {
        opts.Limit = 20
    }

    matches, err := s.repo.FindAll(ctx, func(col *firestore.CollectionRef) firestore.Query {
        q := col.Where("user_ids", "array-contains", userID)

        if opts.Status != "" {
            q = q.Where("status", "==", opts.Status)
        }

        return q.OrderBy("created_at", firestore.Desc).Limit(opts.Limit)
    })
    if err != nil {
        s.logger.Error("failed to list matches",
            zap.String("userID", userID),
            zap.Error(err),
        )
        return nil, err
    }

    return matches, nil
}
```

---

## Service Composition (Orchestration)

Services can depend on other services for complex workflows:

```go
type MatchesService struct {
    repo           Repository
    profileService ProfileService  // Depends on another service
    logger         *zap.Logger
}

func (s *MatchesService) CreateMatch(ctx context.Context, userID, targetUserID string) (*domain.Match, error) {
    // 1. Verify both users exist (orchestrating profile service)
    user1, err := s.profileService.GetByUserID(ctx, userID)
    if err != nil {
        return nil, errors.New("user not found")
    }

    user2, err := s.profileService.GetByUserID(ctx, targetUserID)
    if err != nil {
        return nil, errors.New("target user not found")
    }

    // 2. Business rule: Can't match with yourself
    if userID == targetUserID {
        return nil, errors.New("cannot match with yourself")
    }

    // 3. Business rule: Both users must be active
    if user1.ArchivedAt != time.Time{} || user2.ArchivedAt != time.Time{} {
        return nil, errors.New("cannot match with archived user")
    }

    // 4. Create match
    match := domain.Match{
        ID:        generateID(),
        UserIDs:   []string{userID, targetUserID},
        Status:    "pending",
        CreatedAt: time.Now(),
    }

    if err := s.repo.Set(ctx, match); err != nil {
        return nil, err
    }

    return &match, nil
}
```

---

## Infrastructure Dependencies (Storage, External APIs)

Services can depend on infrastructure interfaces for I/O operations:

```go
// Storage interface (infrastructure provides implementation)
type StorageClient interface {
    GetSignedURL(ctx context.Context, objectPath string, opts SignedURLOptions) (*SignedURLResult, error)
    Delete(ctx context.Context, objectPath string) error
}

type Service struct {
    repo    Repository
    storage StorageClient  // Infrastructure dependency
    logger  *zap.Logger
}

// Service handles domain logic (path construction, ID generation)
func (s *Service) GetPhotoUploadURL(ctx context.Context, userID, contentType string) (*UploadURLResult, error) {
    // 1. Validate
    if userID == "" {
        return nil, ErrValidation
    }

    // 2. Generate business ID (domain logic)
    photoID := uuid.New().String()

    // 3. Construct domain path (domain logic)
    objectPath := fmt.Sprintf("users/%s/photos/%s", userID, photoID)

    // 4. Apply business rules (domain logic)
    maxSize := 3 * 1024 * 1024 // 3MB limit

    // 5. Call infrastructure with complete path
    result, err := s.storage.GetSignedURL(ctx, objectPath, SignedURLOptions{
        Method:      "PUT",
        ContentType: contentType,
        MaxSize:     maxSize,
        ExpiresIn:   15 * time.Minute,
    })
    if err != nil {
        return nil, err
    }

    return &UploadURLResult{
        PhotoID:   photoID,
        UploadURL: result.URL,
        ExpiresAt: result.ExpiresAt,
    }, nil
}
```

**KEY PRINCIPLE**: Infrastructure provides **generic I/O operations**. Services provide **domain-specific logic** (paths, IDs, rules).

---

## Validation Patterns

### Input Validation

```go
func (s *Service) validateCreateInput(input CreateInput) error {
    if input.UserID == "" {
        return errors.New("userID is required")
    }
    if input.DisplayName == "" {
        return errors.New("displayName is required")
    }
    if len(input.DisplayName) < 2 {
        return errors.New("displayName must be at least 2 characters")
    }
    if input.Age < 18 {
        return errors.New("must be 18 or older")
    }
    if input.Age > 150 {
        return errors.New("invalid age")
    }
    return nil
}

func (s *Service) Create(ctx context.Context, input CreateInput) (*domain.Profile, error) {
    if err := s.validateCreateInput(input); err != nil {
        return nil, fmt.Errorf("%w: %s", ErrValidation, err.Error())
    }
    // ... rest of creation logic
}
```

### Domain Rules Validation

```go
func (s *Service) canSendMessage(from, to *domain.Profile) error {
    // Business rule: Both users must be active
    if from.ArchivedAt != time.Time{} {
        return errors.New("your profile is archived")
    }
    if to.ArchivedAt != time.Time{} {
        return errors.New("recipient profile is archived")
    }

    // Business rule: Both must have completed profiles
    if !s.isComplete(from) {
        return errors.New("complete your profile first")
    }
    if !s.isComplete(to) {
        return errors.New("recipient has incomplete profile")
    }

    return nil
}
```

---

## Error Handling Guidelines

### Return Domain Errors

```go
var (
    ErrNotFound      = errors.New("profile not found")
    ErrAlreadyExists = errors.New("profile already exists")
    ErrValidation    = errors.New("validation failed")
    ErrForbidden     = errors.New("access denied")
)
```

### Wrap Errors with Context

```go
func (s *Service) GetByUserID(ctx context.Context, userID string) (*domain.Profile, error) {
    profile, err := s.repo.FindOneBy(ctx, queryFn)
    if err != nil {
        // Wrap repository error with service context
        return nil, fmt.Errorf("failed to get profile for user %s: %w", userID, err)
    }
    return profile, nil
}
```

### Log Errors Before Returning

```go
func (s *Service) Update(ctx context.Context, userID string, input UpdateInput) (*domain.Profile, error) {
    if err := s.repo.Set(ctx, *profile); err != nil {
        s.logger.Error("failed to update profile",
            zap.String("userID", userID),
            zap.String("profileID", profile.ID),
            zap.Error(err),
        )
        return nil, err  // Return error after logging
    }
    return profile, nil
}
```

---

## Common Mistakes

### ❌ Returning HTTP Status Codes

```go
// WRONG: Service returns HTTP concerns
func (s *Service) GetByUserID(ctx context.Context, userID string) (int, *domain.Profile, error) {
    profile, err := s.repo.FindOneBy(ctx, queryFn)
    if err != nil {
        return 404, nil, err  // HTTP status code in service
    }
    return 200, profile, nil
}

// CORRECT: Return domain error, let controller map to HTTP
func (s *Service) GetByUserID(ctx context.Context, userID string) (*domain.Profile, error) {
    profile, err := s.repo.FindOneBy(ctx, queryFn)
    if err != nil {
        return nil, ErrNotFound  // Domain error
    }
    return profile, nil
}
```

### ❌ Direct Firestore Access

```go
// WRONG: Service accessing Firestore directly
func (s *Service) GetByUserID(ctx context.Context, userID string) (*domain.Profile, error) {
    doc, err := s.firestoreClient.Collection("profiles").Doc(userID).Get(ctx)
    // ...
}

// CORRECT: Use repository interface
func (s *Service) GetByUserID(ctx context.Context, userID string) (*domain.Profile, error) {
    profile, err := s.repo.FindOneBy(ctx, queryFn)
    // ...
}
```

### ❌ Missing Context Parameter

```go
// WRONG: No context parameter
func (s *Service) GetByUserID(userID string) (*domain.Profile, error) {
    // How do we handle timeouts/cancellation?
}

// CORRECT: Context as first parameter
func (s *Service) GetByUserID(ctx context.Context, userID string) (*domain.Profile, error) {
    // Can handle timeouts, cancellation, deadlines
}
```

---

## Testing Services

Services are easy to test with `mockery`-generated repository mocks. Generate
the mock (`make generate-mocks`) and script expectations with the typed
`EXPECT()` API — never hand-write a repository double. See the **Mocks** section
of the Go testing guide for setup and rules.

```go
func Test_Service_GetByUserID_ShouldHandleLookup(t *testing.T) {
    logger := zaptest.NewLogger(t)

    t.Run("ShouldReturnProfile_WhenFound", func(t *testing.T) {
        repo := mocks.NewMockRepository(t)
        repo.EXPECT().
            FindOneByUserID(mock.Anything, "user-1").
            Return(&domain.Profile{ID: "123", UserID: "user-1"}, nil).
            Once()

        profile, err := NewService(repo, logger).GetByUserID(t.Context(), "user-1")
        require.NoError(t, err)
        require.Equal(t, "123", profile.ID)
    })

    t.Run("ShouldReturnErrNotFound_WhenMissing", func(t *testing.T) {
        repo := mocks.NewMockRepository(t)
        repo.EXPECT().
            FindOneByUserID(mock.Anything, "user-1").
            Return(nil, ErrNotFound).
            Once()

        profile, err := NewService(repo, logger).GetByUserID(t.Context(), "user-1")
        require.ErrorIs(t, err, ErrNotFound)
        require.Nil(t, profile)
    })
}
```

Construct the mock with `t` so expectations are asserted automatically on
cleanup. See **Level 2: Test Patterns** for more examples.
