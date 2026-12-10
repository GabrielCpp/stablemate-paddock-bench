---
type: concept
slug: http-errors
title: HTTP problem errors
---
# HTTP problem errors

The `exceptions` package is the single place controllers turn a domain or infrastructure
failure into an HTTP response. Every error the API returns to a client is an RFC 9457
"Problem Details" (`application/problem+json`) body: `type`, `title`, `status`, and an
optional `detail`.

- code: `api/internal/app/exceptions/doc.go`, `api/internal/app/exceptions/errors.go::HTTPError`, `api/internal/app/exceptions/errors.go::(*HTTPError).Error`, `api/internal/app/exceptions/errors.go::(*HTTPError).Unwrap`, `api/internal/app/exceptions/errors.go::(*HTTPError).WithDetail`, `api/internal/app/exceptions/errors.go::(*HTTPError).Wrap`
- verify: `api/internal/app/controllers/groups_test.go::Test_GroupsController_ShouldHandleCreateAndGetScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

## Sentinel builders

- `BadRequest(detail)` / `Conflict(detail)` / `NotFound(resource)` / `ValidationError(detail,
  fields)` each clone a package-level sentinel (`ErrBadRequest`, `ErrConflict`, `ErrNotFound`,
  `ErrValidation`, plus unused-so-far `ErrUnauthorized`/`ErrForbidden`/`ErrServiceUnavailable`)
  and attach a client-facing `detail` — `ValidationError` additionally encodes a
  `field -> message` map into `detail` as JSON.
- code: `api/internal/app/exceptions/errors.go::BadRequest`, `api/internal/app/exceptions/errors.go::Conflict`, `api/internal/app/exceptions/errors.go::NotFound`, `api/internal/app/exceptions/errors.go::ValidationError`
- verify: `api/internal/app/controllers/groups_test.go::Test_GroupsController_ShouldHandleCreateAndGetScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

## Writing the response

- `WriteError(w, err)` is the only way a controller emits an error response: it normalizes
  `err` to an `*HTTPError` via `asHTTPError` (any error that isn't already one of the
  sentinel-built `*HTTPError`s becomes a wrapped `ErrInternal`, i.e. a 500), logs the cause when
  the resulting status is `>= 500` using the logger installed by `SetLogger`, sets
  `Content-Type: application/problem+json`, writes the status code, and JSON-encodes the
  `HTTPError` body.
- `SetLogger` is called once during container wiring (see the [expense-split API](../http/api.md)
  `Container`) to install the package-level logger `WriteError` uses for 5xx causes.
- code: `api/internal/app/exceptions/errors.go::WriteError`, `api/internal/app/exceptions/errors.go::asHTTPError`, `api/internal/app/exceptions/errors.go::SetLogger`
- verify: `api/internal/app/controllers/groups_test.go::Test_GroupsController_ShouldHandleCreateAndGetScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`
