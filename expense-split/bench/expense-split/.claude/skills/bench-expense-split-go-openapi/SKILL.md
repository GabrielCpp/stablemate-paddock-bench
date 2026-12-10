---
name: bench-expense-split-go-openapi
description: "Go Backend — OpenAPI Spec & Codegen. Applies to api/pkg/api/openapi.yaml,api/pkg/api/*.gen.go,api/Makefile."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-openapi/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-openapi/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Go Backend — OpenAPI Spec & Codegen

## Authoritative spec location

`api/pkg/api/openapi.yaml` is the single source of truth for all API routes, request shapes, and response shapes. Any copy elsewhere (e.g. `specs/`) is a historical document and must not be used as the working spec.

## Codegen workflow

After any change to `openapi.yaml`:

```bash
cd api && make generate
```

**Generator: `oapi-codegen` v2** (`github.com/oapi-codegen/oapi-codegen/v2`). The Makefile invokes it with **`go run`** (not the npm package) — e.g. `go run github.com/oapi-codegen/oapi-codegen/v2/cmd/oapi-codegen@v2.5.1`, with the version pinned in `api/Makefile` (so no global install is required). It regenerates two files from `openapi.yaml`:
- `-generate types` → `pkg/api/types.gen.go` — all request/response types.
- `-generate chi-server` → `pkg/api/server.gen.go` — the `ServerInterface` (a **chi**-router server) that `internal/app/server.go` must satisfy.

The generated code depends on the `github.com/oapi-codegen/runtime` package. Do not switch to a different OpenAPI generator or server flavor (keep `chi-server`) without coordinating the server composition in `internal/app/server.go`.

**Never** edit `pkg/api/types.gen.go`, `pkg/api/server.gen.go`, or any other `*.gen.go` file by hand.
**Always** commit the regenerated files together with the spec change.

## Adding a new endpoint

1. Add the operation to `api/pkg/api/openapi.yaml` with a `operationId`, request body schema, and response schema.
2. Run `make generate`.
3. Implement the new method on the `Server` struct in `internal/app/server.go` — the Go compiler will fail if the interface is not satisfied.
4. Create or extend the relevant controller in `internal/app/controllers/`.
5. Wire the controller in `internal/app/container.go` if it is new.

## Naming conventions in the spec

- `operationId` values are used by oapi-codegen to name the generated interface methods — use `PascalCase` verbs (`GetProfile`, `UpdateProfile`, `ConfirmPhotoUpload`).
- Response schema `$ref` names become generated Go type names — use `PascalCase` nouns (`Profile`, `Match`, `PhotoUploadUrlResponse`).
- Path parameters use `camelCase` (e.g. `photoId`, not `photo_id`).

## Mobile client codegen

Any breaking change to the spec (removing a field, changing a type, renaming an operation) requires regenerating the Dart client in `app/`:

```bash
cd app && make generate-api
```

**Generator: the OpenAPI Generator — `@openapitools/openapi-generator-cli`** (run via `npx`, generator `-g dart-dio`) against the same `api/pkg/api/openapi.yaml`, regenerating `app/lib/generated/api/`. Coordinate spec changes with whoever is working on the mobile side. See `flutter-api` for the client details.

**Never** remove or rename a field in the spec without updating the Dart client in the same PR.

## Scope boundaries

This file covers the spec location, codegen workflow, adding endpoints, naming conventions, and mobile client coordination. It does **not** cover how the generated types are consumed in controllers — see [`../bench-expense-split-go-architecture/SKILL.md`](../bench-expense-split-go-architecture/SKILL.md). It does **not** cover the mobile side of the API client — see `flutter-api`.
