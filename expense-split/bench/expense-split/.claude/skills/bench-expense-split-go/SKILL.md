---
name: bench-expense-split-go
description: "Go API — Core Principles. Applies to api/**/*.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Go API — Core Principles

**Read this FIRST. Keep these rules in mind for EVERY task.**

---

## Next-Level Instructions

- Backend architecture and layer boundaries: [`../bench-expense-split-go-architecture/SKILL.md`](../bench-expense-split-go-architecture/SKILL.md)
- Controller pattern: [`../bench-expense-split-go-controller/SKILL.md`](../bench-expense-split-go-controller/SKILL.md)
- Service pattern: [`../bench-expense-split-go-service/SKILL.md`](../bench-expense-split-go-service/SKILL.md)
- Repository and Firestore: [`../bench-expense-split-go-repository/SKILL.md`](../bench-expense-split-go-repository/SKILL.md)
- Dependency injection: [`../bench-expense-split-go-di/SKILL.md`](../bench-expense-split-go-di/SKILL.md)
- Error handling: [`../bench-expense-split-go-errors/SKILL.md`](../bench-expense-split-go-errors/SKILL.md)
- Server composition: [`../bench-expense-split-go-server/SKILL.md`](../bench-expense-split-go-server/SKILL.md)
- OpenAPI and generated contracts: [`../bench-expense-split-go-openapi/SKILL.md`](../bench-expense-split-go-openapi/SKILL.md)
- Storage: [`../bench-expense-split-go-storage/SKILL.md`](../bench-expense-split-go-storage/SKILL.md)
- Go CLI: [`../bench-expense-split-go-cli/SKILL.md`](../bench-expense-split-go-cli/SKILL.md)
- Conversion snippets: [`../bench-expense-split-go-snippets/SKILL.md`](../bench-expense-split-go-snippets/SKILL.md)
- Testing: [`../bench-expense-split-go-testing/SKILL.md`](../bench-expense-split-go-testing/SKILL.md)
- Test fixtures & harnesses: [`../bench-expense-split-go-testing-fixtures/SKILL.md`](../bench-expense-split-go-testing-fixtures/SKILL.md)

## Level-3 Subtopics And Examples

- CLI commands: [`../bench-expense-split-go-cli-commands/SKILL.md`](../bench-expense-split-go-cli-commands/SKILL.md)
- DI examples: [`../bench-expense-split-go-di-examples/SKILL.md`](../bench-expense-split-go-di-examples/SKILL.md)
- Domain examples: [`../bench-expense-split-go-domain-examples/SKILL.md`](../bench-expense-split-go-domain-examples/SKILL.md)
- Repository examples: [`../bench-expense-split-go-repository-examples/SKILL.md`](../bench-expense-split-go-repository-examples/SKILL.md)
- REST examples: [`../bench-expense-split-go-rest-examples/SKILL.md`](../bench-expense-split-go-rest-examples/SKILL.md)
- Server examples: [`../bench-expense-split-go-server-examples/SKILL.md`](../bench-expense-split-go-server-examples/SKILL.md)
- Service examples: [`../bench-expense-split-go-service-examples/SKILL.md`](../bench-expense-split-go-service-examples/SKILL.md)
- Testing examples: [`../bench-expense-split-go-testing-examples/SKILL.md`](../bench-expense-split-go-testing-examples/SKILL.md)

---

## Architecture Overview

```
HTTP Request → Controller → Service → Repository → Firestore
     ↓            ↓           ↓            ↓
  Routing    HTTP→Domain  Business    Domain→Entity
             Errors       Logic       Mapping
```

**Golden Rule**: Each layer has ONE job. Never skip layers or mix responsibilities.

---

## The 10 Commandments

### 1. OpenAPI is Source of Truth

- **Before writing code**: Update `pkg/api/openapi.yaml`
- **Generate types**: Run `make generate` (creates `types.gen.go`, `server.gen.go`)
- **Never edit**: `pkg/api/*.gen.go` files

### 2. Dependency Injection Only

- **All wiring**: Happens in `internal/app/container.go`
- **No globals**: No singletons, no package-level variables
- **Pattern**: `Infrastructure → Repository → Service → Controller → Server`

### 3. Layer Boundaries Are Sacred

| Layer              | Responsibility                       | Returns                       | Depends On            |
| ------------------ | ------------------------------------ | ----------------------------- | --------------------- |
| **Controller**     | HTTP concerns (parse, serialize)     | `error` (from exceptions pkg) | Service interfaces    |
| **Service**        | Business logic, validation           | Domain models, domain errors  | Repository interfaces |
| **Repository**     | Firestore CRUD only                  | Domain models                 | Firestore client      |
| **Infrastructure** | Generic I/O (storage, external APIs) | Generic types                 | External clients      |

**Never**:

- Controllers with business logic
- Services with HTTP status codes
- Repositories with business rules
- Infrastructure with domain knowledge

### 4. Domain Models Are Pure

- **Location**: `internal/core/domain/models.go`
- **Contents**: Plain Go structs, zero values (NOT pointers)
- **No dependencies**: No Firestore tags, no HTTP concerns
- **Conversion**: Controllers convert API types ↔ Domain types

### 5. Error Handling Pattern

**Services return domain errors**:

```go
var ErrNotFound = errors.New("profile not found")
return nil, ErrNotFound
```

**Controllers map to HTTP errors**:

```go
if errors.Is(err, profile.ErrNotFound) {
    return exceptions.NotFound("profile")
}
return exceptions.ErrInternal.Wrap(err)
```

**Exception types**: `ErrBadRequest`, `ErrUnauthorized`, `ErrForbidden`, `ErrNotFound`, `ErrConflict`, `ErrInternal`

### 6. Zero Values, Not Pointers

**Domain models**:

```go
type Profile struct {
    DisplayName string    // "" means empty
    Age         int       // 0 means not set
    CreatedAt   time.Time // time.Zero() means not set
}
```

**Check emptiness**: `name != ""`, `age > 0`, `!createdAt.IsZero()`

**OpenAPI**: Make fields optional (not in `required` array), NOT `nullable: true`

### 7. Server Uses Delegation, Not Embedding

```go
type Server struct {
    api.Unimplemented  // Provides 501 for unimplemented endpoints
    profile *controllers.ProfileController
}

// Explicit delegation (NOT embedding)
func (s *Server) GetProfile(w http.ResponseWriter, r *http.Request) {
    s.profile.GetProfile(w, r)
}
```

**Why**: Embedding causes "ambiguous selector" errors with `Unimplemented`.

### 8. Tests Are Co-Located

- **File naming**: `profile.go` → `profile_test.go` (same directory)
- **Integration tests**: `func TestIntegration_<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>](t *testing.T)` for one server, emulator, HTTP, storage, or cross-layer behavior; use `TestIntegration_<ThingToTest>_ShouldHandle<ScenarioGroup>` when behavior-named subtests share setup
- **Unit/isolated tests**: `func Test_<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>](t *testing.T)` for one fake, local helper, pure function, command helper, or in-memory behavior; use `Test_<ThingToTest>_ShouldHandle<ScenarioGroup>` when behavior-named subtests share setup
- **Shared fixtures & harnesses**: reusable test data and dependency wiring belong in `<topic>_test_helpers.go` files under shared support packages (e.g. `internal/testenv/...`), **not** `*_test.go` — `BuildX(in X) (X, error)` merge-with-defaults builders for data and `NewXHarness(t, …)` helpers for wiring. See [`../bench-expense-split-go-testing-fixtures/SKILL.md`](../bench-expense-split-go-testing-fixtures/SKILL.md)
- **Never**: `func TestFunctionName(t *testing.T)` without either `TestIntegration_` or `Test_`
- **Never**: Separate `test/` or `tests/` directories
- **Before writing or updating Go tests**: load and follow `../bench-expense-split-go-testing/SKILL.md`. Treat it as the canonical Go test instruction set, including explicit category plus `Should` behavior naming in either top-level tests or suite subtests, `require`-only assertions, the mandatory AAA `buildData`/`callFunction(t, data)` shape, mockery-generated mocks, and integration-test shape rules. For shared fixtures, builders, and DI harnesses, also load `../bench-expense-split-go-testing-fixtures/SKILL.md`.

### 9. Context First, Logger Via DI

- **Services**: First param is always `context.Context`
- **Logging**: Inject `*zap.Logger` via constructor
- **No globals**: Pass logger through dependency injection

### 10. Firestore Field Naming

- **Entities**: Use `firestore:"snake_case"` tags
- **Test data**: Match entity field names exactly (snake_case)
- **Collections**: Singular names (`"profiles"`, not `"Profiles"`)

---

## File Organization Quick Map

```
api/
├── pkg/api/
│   ├── openapi.yaml          # SOURCE OF TRUTH (edit this)
│   ├── types.gen.go          # Generated (never edit)
│   └── server.gen.go         # Generated (never edit)
│
├── internal/app/             # HTTP layer
│   ├── container.go          # DI wiring (ALL dependencies here)
│   ├── server.go             # Composite server (delegates to controllers)
│   ├── controllers/          # HTTP handlers (thin, delegate to services)
│   ├── exceptions/           # HTTP error types
│   └── auth/                 # Firebase auth middleware
│
├── internal/core/            # Business logic
│   ├── domain/models.go      # Pure domain models
│   └── services/             # Business logic (services here)
│
└── internal/io/              # Infrastructure
    ├── db/                   # Firestore repositories
    │   ├── repository.go     # Generic Repository[T, E]
    │   ├── entities.go       # Firestore document entities
    │   └── mappings.go       # Domain ↔ Entity converters
    └── storage/              # Firebase Storage, OpenAI, etc.
```

---

## Decision Trees

### Adding a New Endpoint

```
1. Define in openapi.yaml
   └─→ Add path, operationId, request/response schemas
2. Run make generate
   └─→ Creates ServerInterface method signature
3. Implement controller method
   └─→ Parse request → Call service → Map errors → Return response
4. Create or update service
   └─→ Business logic, return domain models
5. Wire in container.go
   └─→ Add to DI container if new controller/service
6. Write integration test
   └─→ Use test template from Level 2
```

### Handling Errors

```
Service layer:
  └─→ Return domain error (errors.New("not found"))

Controller layer:
  └─→ Map domain error to HTTP error:
      if errors.Is(err, ErrNotFound) {
          return exceptions.NotFound("resource")
      }
      return exceptions.ErrInternal.Wrap(err)

Response:
  └─→ exceptions.WriteError(w, err)
```

### Working with Optional Fields

```
OpenAPI:
  └─→ Don't include in required array (NOT nullable: true)

Generated API type:
  └─→ Field becomes *string, *int, *time.Time

Convert to domain:
  └─→ if apiModel.Field != nil { domain.Field = *apiModel.Field }

Convert to API:
  └─→ if domain.Field != "" { apiModel.Field = &domain.Field }
```

---

## LLM hygiene — run before finishing

After every code change, run these commands and fix all failures before handing back to the user:

```bash
cd api && make lint && make test
```

- `make lint` → `golangci-lint run` — catches unused vars, missing error checks, import order.
- `make test` → `go test -timeout=30s ./...` — fails fast on the first broken test.

**Never** hand the task back while either command is failing.

## Validation Checklist (Run After Code Generation)

Before committing, verify:

- [ ] Updated `openapi.yaml` BEFORE writing code
- [ ] Ran `make generate` to update generated types
- [ ] Controller method signature matches `ServerInterface`
- [ ] Service accepts `context.Context` as first parameter
- [ ] Domain models use zero values (not pointers for scalars)
- [ ] Errors use `exceptions` package (not raw HTTP codes)
- [ ] Test file is co-located (`*_test.go` in same directory)
- [ ] Every Go test starts with either `TestIntegration_` or `Test_` and uses `<ThingToTest>_Should<ExpectedResult>[_When<AlternateScenario>]`, or uses `<ThingToTest>_ShouldHandle<ScenarioGroup>` with behavior-named subtests
- [ ] Any Go test changes follow `../bench-expense-split-go-testing/SKILL.md` (AAA `buildData`/`callFunction` shape, mockery-generated mocks)
- [ ] Shared fixtures/harnesses follow `../bench-expense-split-go-testing-fixtures/SKILL.md` (`<topic>_test_helpers.go`, `BuildX` merge builders, `NewXHarness`)
- [ ] Firestore fields use `snake_case` tags
- [ ] All dependencies wired in `container.go`
- [ ] `make lint && make test` passes

---

## When to Reference Level 2/3

**Level 2 (Detailed Patterns)**: Reference when implementing:

- Repository pattern with generic Repository[T, E]
- Auth middleware and context extraction
- Test templates (integration, unit)
- Infrastructure layer (storage, external APIs)

**Level 3 (Surface-Specific Examples)**: Reference when:

- Building your first endpoint, but load only the relevant example files for the surfaces you are touching
- Stuck on error handling flow in a controller (`../bench-expense-split-go-rest-examples/SKILL.md`)
- Need to see working test patterns (`../bench-expense-split-go-testing-examples/SKILL.md`)
- Implementing complex business logic (`../bench-expense-split-go-service-examples/SKILL.md`)

---

## Common Pitfalls

❌ **Editing generated files** (`pkg/api/*.gen.go`)
✅ Update `openapi.yaml` and regenerate

❌ **Business logic in controllers**
✅ Controllers parse → delegate to service → serialize

❌ **Services returning HTTP status codes**
✅ Services return domain errors, controllers map to HTTP

❌ **Using pointers for optional fields in domain models**
✅ Use zero values (`""`, `0`, `time.Zero()`)

❌ **Embedding controllers in Server struct**
✅ Use explicit delegation methods

❌ **Tests in separate directories**
✅ Co-locate tests with source files

❌ **Writing Go tests from memory or generic Go habits**
✅ Load `../bench-expense-split-go-testing/SKILL.md` first and follow its category plus `Should` behavior naming for top-level tests or suite subtests, `require`-only, context, and integration-test shape rules

❌ **Global loggers or singletons**
✅ Pass via dependency injection

---

**Next Steps**:

- For detailed implementation patterns
  - ../bench-expense-split-go-controller/SKILL.md
  - ../bench-expense-split-go-repository/SKILL.md
  - ../bench-expense-split-go-service/SKILL.md
  - ../bench-expense-split-go-testing/SKILL.md
  - ../bench-expense-split-go-testing-fixtures/SKILL.md
- For working code examples → Load the level-3 `.examples.md` file for the specific surface you are changing
- For specific questions → Ask which pattern to reference
