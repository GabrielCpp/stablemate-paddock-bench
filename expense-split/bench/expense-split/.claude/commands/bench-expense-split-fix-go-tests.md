---
description: "Diagnose and fix failing Go tests"
metadata:
  generated_by: farrier
  source: library/prompts/go/fix-go-tests.md
  resolve: "farrier source .claude/commands/bench-expense-split-fix-go-tests.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Fix & Troubleshoot Go Tests — Automated Prompt

Use this prompt to systematically reproduce, diagnose, fix, and validate test failures in the Bench-Expense-Split Go API. Follow the checklist and commands below to ensure fixes align with project guidelines and remain CI-safe.

## Goal

- Reproduce failing Go tests locally, gather diagnostics, apply minimal fixes following project architecture patterns, and validate via `go test ./...` and local emulator integration.

## Context / Project-specific notes

- **Go API**: Go 1.24+ in `api/` directory
- **Test Location**: Tests co-located with source (`*_test.go` in same directory as `*.go`)
- **Firebase Emulators**: Tests require Auth, Firestore, and Storage emulators running
- **Test Types**:
  - Integration tests: `TestIntegration_<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>]` - require full server, HTTP handlers, emulators, storage, or cross-layer behavior
  - Unit/isolated tests: `Test_<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>]` - test individual functions, command helpers, local dependency boundaries, or in-memory behavior
  - Shared-setup suites: `TestIntegration_<ThingToTest>_ShouldHandle<ScenarioGroup>` or `Test_<ThingToTest>_ShouldHandle<ScenarioGroup>` with subtests named `Should<ExpectedResult>[_When<AlternateScenario>]`
  - Plain `TestBehavior` names and names without `Should` are invalid
- **Architecture**: Follow layered architecture (Controller → Service → Repository → Firestore)
- **Code Generation**: API types in `api/pkg/api/*.gen.go` are generated from `api/pkg/api/openapi.yaml`
- **Environment**: Tests use `.env` file for configuration (Firebase project, ports, etc.)
- **Key Guidelines**: `../skills/bench-expense-split-go/SKILL.md`, `../skills/bench-expense-split-go-architecture/SKILL.md`, `../skills/bench-expense-split-go-testing/SKILL.md`, plus domain-specific Go instruction files such as `../skills/bench-expense-split-go-cli/SKILL.md`, `../skills/bench-expense-split-go-cli-commands/SKILL.md`, `../skills/bench-expense-split-go-openapi/SKILL.md`, `../skills/bench-expense-split-go-repository/SKILL.md`, `../skills/bench-expense-split-go-server/SKILL.md`, or `../skills/bench-expense-split-go-storage/SKILL.md` when touched paths require them.
- **Blocking test standard**: Before editing Go tests, load and follow `../skills/bench-expense-split-go-testing/SKILL.md` plus any relevant Go API or Go CLI instructions. `go.testing` is canonical for naming, suite shape, integration-test shape, fixtures, `require` usage, direct `testing.T` failure bans, and context rules. If this prompt appears to disagree with `go.testing`, follow `go.testing` and update this prompt.
- **Skill loading**: If the assistant environment supports skills, explicitly use the generated Go testing skill before writing or updating Go tests. Do not rely only on automatic path matching.

## Checklist & Steps

### 1. Reproduce the failure locally

Start Firebase emulators first (required for integration tests):

```bash
cd api
firebase emulators:start  # Terminal 1 - keeps running
```

Run tests in another terminal:

```bash
cd api
source .env             # Load environment variables
go test ./... -v        # Run all tests with verbose output

# Or target specific package:
go test ./internal/app/controllers/... -v
go test ./internal/core/services/... -v
go test ./internal/io/... -v

# Or single test:
go test ./internal/app/controllers/ -v -run TestIntegration_GetResource_ShouldReturnResource
```

**Capture failing test output**:

- Test names (e.g., `TestIntegration_GetResource_ShouldReturnResource_WhenResourceExists/returns_404_when_not_found`)
- Stack traces showing file:line numbers
- Assertion failures showing expected vs actual values
- Any panic messages or compilation errors

### 2. Gather diagnostics and artifacts

**For compilation/build errors**:

- Run `go build ./...` to verify all packages compile
- Check if generated files are stale: `make generate` and retry
- Verify imports and package names match directory structure

**For integration test failures**:

- Verify Firebase emulators are running: check `http://localhost:4000` UI
- Check emulator logs for Firestore operations and errors
- Confirm `.env` has correct values: `FIREBASE_PROJECT_ID`, emulator ports
- Look for authentication issues (internal auth token format, middleware)
- Verify test data seeding in Firestore (use emulator UI to inspect collections)

**For assertion failures**:

- Compare expected vs actual values in test output
- Check if domain model → API type conversions are correct
- Verify Firestore entity field names match `firestore:"snake_case"` tags
- Look for nil pointer dereferences in optional field handling

**For flaky tests**:

- Run test multiple times: `go test -count=10 ./internal/app/controllers/ -run TestIntegration_GetResource_ShouldReturnResource`
- Check for timing issues (add retries or proper synchronization)
- Verify Firestore collection cleanup between test runs
- Look for leaked goroutines or background processes

### 3. Classify failure type & apply project-specific fixes

#### Compilation / static errors

- **Generated files stale**: Run `make generate` after OpenAPI changes
- **Import cycle**: Refactor to respect layer boundaries (Controller → Service → Repository)
- **Type mismatch**: Check domain model vs API type conversions, use proper pointer handling

#### Architecture violations

❌ **Controller with business logic** → Move logic to service layer  
❌ **Service with HTTP status codes** → Return domain errors, let controller map to HTTP  
❌ **Repository with business rules** → Move validation to service  
❌ **Direct Firestore access from controller** → Add repository layer

✅ Follow the golden rule: `HTTP → Controller → Service → Repository → Firestore`

#### Test structure issues

- **Test in wrong location**: Move `*_test.go` to same directory as source file
- **Wrong test naming**: Integration tests start with `TestIntegration_`, isolated tests start with `Test_`, and behavior must appear as either `<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>]` for one scenario or `<ThingToTest>_ShouldHandle<ScenarioGroup>` with `Should<ExpectedResult>[_When<AlternateScenario>]` subtests for shared-setup suites
- **Wrong assertion library**: Remove `github.com/stretchr/testify/assert` and replace `assert.*` calls with `require.*`
- **Wrong direct test failure**: Replace `t.Fatal`, `t.Fatalf`, `t.FailNow`, `t.Error`, and `t.Errorf` with `require.*`
- **Wrong test context**: Replace `context.Background()` in tests with `t.Context()` unless the test explicitly verifies background-context behavior
- **Large setup blob**: Move setup into `buildData()` for inputs and `callFunction(t, data)` for test setup plus invocation
- **Repeated fixture setup**: Move reusable package-specific test data into `test_helpers_test.go` fixture builders with deterministic defaults and `With*` partial overrides
- **Split shared-setup suite**: Merge separate top-level tests into one `ShouldHandle<ScenarioGroup>` suite when they share setup but vary endpoint, command action, method, request body, seeded data, or expected result
- **Missing integration test structure**: `TestIntegration_` tests follow the integration template (see `../skills/bench-expense-split-go-testing/SKILL.md`):
  1. Setup (load settings, create container, start server)
  2. Define `testData` struct
  3. Define `buildData()` for happy path
  4. Define `callFunction(t, data)` that clears DB, seeds data, makes request
  5. Write test cases using `data := buildData()` with modifications

#### Domain model & entity mapping errors

- **Pointer handling**: Domain models use zero values, NOT pointers for optional fields
  - Correct: `type Resource struct { DisplayName string }` (empty string = not set)
  - Avoid: `type Resource struct { DisplayName *string }`
- **Firestore field names**: Entities use `firestore:"snake_case"` tags
  - Test seed data MUST match: `map[string]interface{}{"display_name": "Alice"}`
  - NOT camelCase: `{"displayName": "Alice"}` ← will fail
- **Optional field conversion**: API types use pointers, domain uses zero values

  ```go
  // API → Domain
  if apiModel.DisplayName != nil {
      domain.DisplayName = *apiModel.DisplayName
  }

  // Domain → API
  if domain.DisplayName != "" {
      apiModel.DisplayName = &domain.DisplayName
  }
  ```

#### Error handling issues

- **Services return domain errors**: Use `errors.New()` or custom error types
  ```go
  var ErrNotFound = errors.New("resource not found")
  return nil, ErrNotFound
  ```
- **Controllers map to HTTP errors**: Use `exceptions` package
  ```go
  if errors.Is(err, resource.ErrNotFound) {
      return exceptions.NotFound("resource")
  }
  return exceptions.ErrInternal.Wrap(err)
  ```
- **Never**: Return HTTP status codes from services or repositories

#### Integration test setup problems

- **Server not starting**: Add `time.Sleep(100 * time.Millisecond)` after `go server.ListenAndServe()`
- **Firestore cleanup**: Ensure `clearCollection()` helper is called in test function
- **Auth token format**: Internal auth uses `Bearer internal-token-{userID}` format
- **Settings loading**: Always load from `.env`: `settings, err := app.LoadSettings()`

### 4. Test-driven fix process

**For bugs in business logic**:

1. Write failing test that reproduces the bug (unit or integration)
2. Implement minimal fix in appropriate layer (service, repository, controller)
3. Run specific test to verify it passes: `go test -run TestName`
4. Run full test suite: `go test ./...`
5. Verify no regressions in related functionality

**For architectural issues**:

1. Identify which layer is violating boundaries
2. Create proper layer (e.g., add missing service or repository)
3. Update `internal/app/container.go` to wire new dependencies
4. Move logic to correct layer
5. Update or add tests for each layer
6. Verify integration test still passes end-to-end

**For OpenAPI contract changes**:

1. Update `api/pkg/api/openapi.yaml` first (source of truth)
2. Run `make generate` to regenerate types
3. Fix compilation errors in controllers (update signatures)
4. Update request/response conversions (API ↔ Domain)
5. Update integration tests to match new contract
6. Verify API documentation reflects changes

### 5. Add diagnostics where helpful

**Test logging**:

- Use `t.Logf()` for debug output during test execution
- Log request/response bodies when debugging HTTP calls
- Print Firestore query results to verify data seeding

**Error context**:

- Wrap errors with context: `fmt.Errorf("failed to get resource: %w", err)`
- Include relevant IDs in error messages: `fmt.Errorf("resource not found: %s", userID)`

**Test helpers**:

- Extract common setup into helper functions (already in `helpers_test.go`)
- Create fixtures for common test data structures
- Add assertion helpers for domain-specific validations

### 6. Validation checklist (before committing)

Run through this checklist to ensure fixes follow project guidelines:

- [ ] Updated `openapi.yaml` if endpoint contract changed
- [ ] Ran `make generate` and committed generated files
- [ ] Controller method signature matches `ServerInterface`
- [ ] Service accepts `context.Context` as first parameter
- [ ] Domain models use zero values (not pointers for optional scalars)
- [ ] Errors use `exceptions` package in controllers, domain errors in services
- [ ] Test file is co-located (`*_test.go` in same directory)
- [ ] Every top-level test starts with either `TestIntegration_` or `Test_` and uses `<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>]`, or uses `<ThingToTest>_ShouldHandle<ScenarioGroup>` with behavior-named subtests
- [ ] Integration tests follow mandatory structure (setup, testData, buildData, callFunction, cases)
- [ ] Isolated tests use the integration-style shape only when it improves readability
- [ ] Related scenarios with shared setup are grouped under one `ShouldHandle<ScenarioGroup>` suite
- [ ] Reusable package-specific test data lives in `test_helpers_test.go` fixtures with deterministic defaults and partial override methods
- [ ] Test uses `require` only, with no `testify/assert` import and no `assert.*` calls
- [ ] Test uses `require.*` instead of direct `testing.T` failure methods
- [ ] Test-created contexts use `t.Context()`, not `context.Background()`
- [ ] Firestore entity fields use `snake_case` tags
- [ ] Test seed data uses `snake_case` field names
- [ ] All dependencies wired in `container.go`
- [ ] No business logic in controllers
- [ ] No HTTP status codes in services
- [ ] No validation logic in repositories

**Architecture compliance**:

```bash
# Verify no architectural violations
grep -r "http.StatusCode" internal/core/  # Should return nothing (no HTTP in services)
grep -r "firestore" internal/app/controllers/  # Should return nothing (no direct DB access)
```

### 7. Run full test suite

After fixes, validate everything passes:

```bash
cd api

# Ensure emulators are running
firebase emulators:start &  # If not already running

# Load environment and run all tests
source .env && go test ./... -v

# Run tests with coverage
go test ./... -coverprofile=coverage.out
go tool cover -html=coverage.out  # View coverage report

# Run tests with race detector
go test -race ./...

# Run specific packages
go test ./internal/app/controllers/... -v
go test ./internal/core/services/... -v
go test ./internal/io/db/... -v
```

### 8. CI validation

Before pushing:

- [ ] All tests pass locally with emulators
- [ ] No compilation warnings: `go build ./...`
- [ ] Code formatted: `go fmt ./...`
- [ ] Linting passes: `golangci-lint run` (if configured)
- [ ] Generated files committed: `api/pkg/api/*.gen.go`
- [ ] No debug code or commented-out tests

If CI fails:

- Collect CI logs and compare with local environment
- Check for environment variable differences (Firebase project ID, ports)
- Verify emulators are configured in CI
- Look for timing-related failures (may need longer waits in CI)

### 9. Best practices & patterns (project-specific)

**Dependency Injection**:

- All wiring happens in `container.go` - NEVER use globals or singletons
- Pass interfaces, not concrete implementations
- Example: Service receives `ResourceRepository` interface, not `*FirestoreResourceRepo`

**Firestore operations**:

- Use `Repository[DomainModel, EntityModel]` generic pattern
- Entity structs in `internal/io/db/entities.go` with `firestore:"snake_case"` tags
- Mapping functions in `internal/io/db/mappings.go` (domain ↔ entity)
- Collections use plural names, such as `"resources"`, `"items"`, and `"events"`

**Test data seeding**:

```go
// CORRECT: snake_case matching entity tags
resourceDoc := map[string]interface{}{
    "user_id":      "user-123",
    "display_name": "Alice Johnson",
    "bio":          "Software engineer",
    "age":          28,
    "created_at":   time.Now(),
    "updated_at":   time.Now(),
}

// WRONG: camelCase will not match Firestore fields
resourceDoc := map[string]interface{}{
    "userId":      "user-123",     // ❌ Won't work
    "displayName": "Alice Johnson", // ❌ Won't work
}
```

**Zero values vs pointers**:

```go
// Domain models (internal/core/domain/models.go)
type Resource struct {
    DisplayName string    // "" = not set (NOT *string)
    Age         int       // 0 = not set (NOT *int)
    CreatedAt   time.Time // time.Zero() = not set
}

// API types (api/pkg/api/types.gen.go - auto-generated)
type Resource struct {
    DisplayName *string    `json:"displayName,omitempty"`
    Age         *int       `json:"age,omitempty"`
    CreatedAt   *time.Time `json:"createdAt,omitempty"`
}
```

**Error handling flow**:

```go
// Service layer (internal/core/services/)
func (s *ResourceService) GetResource(ctx context.Context, userID string) (*domain.Resource, error) {
    resource, err := s.repo.Get(ctx, userID)
    if err != nil {
        if errors.Is(err, ErrNotFound) {
            return nil, ErrResourceNotFound  // Domain error
        }
        return nil, fmt.Errorf("failed to get resource: %w", err)
    }
    return resource, nil
}

// Controller layer (internal/app/controllers/)
func (c *ResourceController) GetResource(w http.ResponseWriter, r *http.Request) {
    resource, err := c.service.GetResource(r.Context(), userID)
    if err != nil {
        if errors.Is(err, service.ErrResourceNotFound) {
            exceptions.WriteError(w, exceptions.NotFound("resource"))
            return
        }
        exceptions.WriteError(w, exceptions.ErrInternal.Wrap(err))
        return
    }

    // Convert domain → API type
    apiResource := toAPIResource(resource)
    httputil.WriteJSON(w, http.StatusOK, apiResource)
}
```

**Server delegation pattern**:

```go
// internal/app/server.go
type Server struct {
    api.Unimplemented  // Provides 501 for unimplemented endpoints
    resource *controllers.ResourceController
    related *controllers.RelatedController
}

// MUST use explicit delegation, NOT embedding
func (s *Server) GetResource(w http.ResponseWriter, r *http.Request) {
    s.resource.GetResource(w, r)
}

// ❌ DON'T embed controllers - causes ambiguous selector errors
```

### 10. Commands quick-reference

```bash
# Start development environment
cd api
firebase emulators:start &  # Terminal 1 (keep running)
source .env && air          # Terminal 2 (server with hot reload)

# Run tests
source .env && go test ./... -v           # All tests
go test ./internal/app/controllers/ -v    # Controller integration tests
go test -run TestIntegration_GetResource_ShouldReturnResource   # Specific test
go test -count=10 -run TestName           # Run test multiple times (flaky check)
go test -race ./...                       # Race detector

# Code generation
make generate                # Generate from OpenAPI spec
./scripts/generate.sh        # Alternative

# Build and validate
go build ./...              # Compile all packages
go fmt ./...                # Format code
go mod tidy                 # Clean up dependencies
go vet ./...                # Static analysis

# Coverage
go test ./... -coverprofile=coverage.out
go tool cover -html=coverage.out  # View in browser
go tool cover -func=coverage.out  # Terminal summary

# Debugging
go test -v -run TestName 2>&1 | tee test.log  # Save output
curl -v http://localhost:18080/v1/resource \
  -H "Authorization: Bearer internal-token-user-123"  # Test endpoint locally
```

### 11. PR template for test fixes

**Title**: `fix: stabilize {test name} - {brief description}`

**Body**:

```markdown
## Problem

- Reproduced failing tests: [list test names]
- Root cause: [1-2 sentences explaining what was wrong]

## Changes

- [ ] List code changes (e.g., "Fixed nil pointer in resource service")
- [ ] List test changes (e.g., "Updated test data to use snake_case fields")
- [ ] List architectural improvements (e.g., "Moved validation to service layer")

## Architecture Compliance

- [ ] Follows layer boundaries (Controller → Service → Repository)
- [ ] Domain models use zero values (no pointers for scalars)
- [ ] Errors properly mapped (domain errors in service, HTTP in controller)
- [ ] Tests co-located and properly named
- [ ] Firestore entities use snake_case tags

## Validation

- [ ] All tests pass locally: `go test ./... -v`
- [ ] No compilation warnings: `go build ./...`
- [ ] Generated files up to date: `make generate`
- [ ] Tested with Firebase emulators
- [ ] No race conditions: `go test -race ./...`

## Related Files

- Instructions followed: `../skills/bench-expense-split-go/SKILL.md`, `../skills/bench-expense-split-go-testing/SKILL.md`
- Files modified: [list key files]
```

## Acceptance Criteria

- [ ] All tests pass: `go test ./... -v` exits with code 0
- [ ] Integration tests work with Firebase emulators
- [ ] No architectural violations (grep checks pass)
- [ ] Domain models use zero values consistently
- [ ] Firestore field naming uses snake_case
- [ ] Error handling follows project pattern
- [ ] Tests follow mandatory structure template
- [ ] All dependencies wired in `container.go`
- [ ] Generated files are up to date
- [ ] Code follows project conventions from the relevant Go instruction files

## Reference Documentation

Critical instruction files to follow:

- `../skills/bench-expense-split-go/SKILL.md` - Core principles and architecture
- `../skills/bench-expense-split-go-testing/SKILL.md` - Test patterns and templates
- `../skills/bench-expense-split-go-controller/SKILL.md` - Controller layer patterns
- `../skills/bench-expense-split-go-service/SKILL.md` - Service layer patterns
- `../skills/bench-expense-split-go-repository/SKILL.md` - Repository/DB layer patterns
- `../skills/bench-expense-split-go-testing-examples/SKILL.md` - Level-3 testing examples
- `../skills/bench-expense-split-go-rest-examples/SKILL.md` - Level-3 REST examples when controller or OpenAPI behavior is involved

## Usage

To run fixes based on this prompt, give the assistant this prompt file and the failing test scope:

```
Use `bench-expense-split-fix-go-tests.md` to validate and fix all failing Go tests.
```

Or for specific tests:

```
Use `bench-expense-split-fix-go-tests.md` for integration tests in `api/internal/app/controllers/`.
```
