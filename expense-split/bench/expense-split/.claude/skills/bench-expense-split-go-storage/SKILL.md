---
name: bench-expense-split-go-storage
description: "Go Backend — Storage (Firebase / GCS). Applies to api/internal/io/storage/**/*.go,api/internal/core/services/**/service.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-storage/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-storage/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Go Backend — Storage (Firebase / GCS)

## Architecture

File storage uses Firebase Storage (backed by Google Cloud Storage). The implementation lives in `internal/io/storage/firebase.go`. Services access storage through a `StorageClient` interface defined in the consuming service package — never the concrete `FirebaseStorage` type.

```
internal/io/storage/firebase.go          ← concrete implementation
internal/core/services/profile/service.go ← defines StorageClient interface
internal/app/container.go                ← wires storageClient → service
```

**Never** import `internal/io/storage` from `internal/core/`. The service defines its own interface.

## StorageClient interface

Each service that needs storage defines a minimal interface in its own package:

```go
// internal/core/services/profile/service.go
type StorageClient interface {
    GetSignedURL(ctx context.Context, objectPath string, opts storage.SignedURLOptions) (*storage.SignedURLResult, error)
    Exists(ctx context.Context, objectPath string) (exists bool, size int64, contentType string, err error)
    Delete(ctx context.Context, objectPath string) error
}
```

The interface references `storage.SignedURLOptions` and `storage.SignedURLResult` — these are plain value structs in `internal/io/storage/` and are the only types imported from that package.

**Never** define a monolithic `StorageClient` interface in a shared package. Each service declares only the methods it uses.

## Value types

```go
// internal/io/storage/firebase.go

type SignedURLOptions struct {
    Method      string // "PUT" for upload, "GET" for download
    ContentType string // MIME type for uploads (e.g. "image/jpeg")
    MaxSize     int64  // Max content length in bytes (0 = no limit)
}

type SignedURLResult struct {
    URL       string    // The signed URL to use
    Method    string    // HTTP method: "PUT" (production) or "POST" (emulator)
    ExpiresAt time.Time // When the URL expires
}
```

The `Method` field in `SignedURLResult` differs between production (`PUT`) and the Firebase emulator (`POST`). The mobile client must read this field and use the correct HTTP method.

## Object path convention

Storage paths follow this pattern:

```
users/{userID}/photos/{photoID}
```

Paths are stored in Firestore as **object paths** (not full URLs). Signed URLs are generated on-demand when serving responses.

## Signed URL generation pattern (service layer)

The three-step upload flow is orchestrated by the service:

### Step 1: Generate signed upload URL

```go
func (s *Service) GetPhotoUploadURL(ctx context.Context, userID string, input *GetPhotoUploadURLInput) (*GetPhotoUploadURLResult, error) {
    // 1. Business validation (e.g. max 9 photos)
    // 2. Generate unique ID
    photoID := uuid.New().String()
    objectPath := fmt.Sprintf("users/%s/photos/%s", userID, photoID)

    // 3. Request signed URL from storage
    result, err := s.storage.GetSignedURL(ctx, objectPath, storage.SignedURLOptions{
        Method:      "PUT",
        ContentType: input.ContentType,
        MaxSize:     3 * 1024 * 1024, // 3 MB
    })
    if err != nil {
        return nil, fmt.Errorf("failed to get signed URL: %w", err)
    }

    return &GetPhotoUploadURLResult{
        PhotoID:      photoID,
        ObjectName:   objectPath,
        UploadURL:    result.URL,
        UploadMethod: result.Method,
        ExpiresAt:    result.ExpiresAt,
    }, nil
}
```

### Step 2: Client uploads directly to GCS (not handled by backend)

### Step 3: Confirm upload

```go
func (s *Service) ConfirmPhotoUpload(ctx context.Context, userID string, input *ConfirmPhotoUploadInput) (*domain.Photo, error) {
    objectPath := fmt.Sprintf("users/%s/photos/%s", userID, input.PhotoID)

    // 1. Verify file exists in storage
    exists, size, contentType, err := s.storage.Exists(ctx, objectPath)
    if err != nil || !exists {
        return nil, ErrFileNotUploaded
    }

    // 2. Validate size and content type
    if size > 3*1024*1024 {
        return nil, ErrFileTooLarge
    }
    if !isAllowedContentType(contentType) {
        return nil, ErrValidation
    }

    // 3. Create domain model and persist
    photo := domain.Photo{
        ID:               input.PhotoID,
        URL:              objectPath,
        ContentType:      contentType,
        Size:             size,
        DisplayOrder:     input.DisplayOrder,
        ModerationStatus: "pending",
    }

    // 4. Update profile with new photo
    // ...

    return &photo, nil
}
```

## Adding storage to a new service

1. **Define the interface** in your service package, declaring only the methods you need:

```go
// internal/core/services/listing/service.go
type StorageClient interface {
    GetSignedURL(ctx context.Context, objectPath string, opts storage.SignedURLOptions) (*storage.SignedURLResult, error)
    Delete(ctx context.Context, objectPath string) error
}
```

2. **Accept it via constructor**:

```go
func NewService(repo Repository, storage StorageClient) *Service {
    return &Service{repo: repo, storage: storage}
}
```

3. **Wire in container.go** — the same `storageClient` instance is passed to all services that need it:

```go
// internal/app/container.go — inside NewContainer
storageClient, err := storage.NewFirebaseStorage(ctx, settings.GCSBucket, settings.GoogleCredentials, logger)
// ...
listingService := listing.NewService(listingRepo, storageClient)
```

`storageClient` satisfies any service-local `StorageClient` interface because `*storage.FirebaseStorage` implements all three methods (`GetSignedURL`, `Exists`, `Delete`).

## Emulator support

`FirebaseStorage` auto-detects the emulator via `STORAGE_EMULATOR_HOST` env var. In emulator mode:
- Signed URLs point to `http://host:port/upload/storage/v1/b/{bucket}/o?uploadType=media&name={path}`
- The upload method changes from `PUT` (production) to `POST` (emulator)
- No real IAM signing happens; URLs are plain HTTP

The mobile client reads `UploadMethod` from the API response to handle both cases.

## FirebaseStorage methods reference

| Method | Signature | Use when |
|---|---|---|
| `GetSignedURL` | `(ctx, objectPath, SignedURLOptions) → (*SignedURLResult, error)` | Generating upload or download URLs |
| `Exists` | `(ctx, objectPath) → (exists bool, size int64, contentType string, err error)` | Confirming an upload succeeded |
| `Delete` | `(ctx, objectPath) → error` | Removing a file (e.g. photo deletion) |

## Scope boundaries

This file covers the `FirebaseStorage` implementation, the `StorageClient` interface pattern, object paths, signed URL generation, the three-step upload flow, emulator support, and how to wire storage into a new service. It does **not** cover the mobile-side upload flow — see `flutter-api`. It does **not** cover the controller layer for upload endpoints — see [`../bench-expense-split-go-controller/SKILL.md`](../bench-expense-split-go-controller/SKILL.md).
