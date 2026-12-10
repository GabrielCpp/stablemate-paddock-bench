---
type: concept
slug: group
title: group
---
# group

A shared-cost group: the resource a person creates to attach later expenses and balances to.
Consumed by the [create-group](../http/api.md#create-group) and
[get-group](../http/api.md#get-group) endpoints.

- code: `api/internal/core/domain/doc.go`, `api/internal/core/domain/models.go::Group`
- verify: `api/internal/core/services/group/service_test.go::Test_Service_Create_ShouldHandleCreateScenarios`,
  `api/internal/core/services/group/service_test.go::Test_Service_Get_ShouldHandleGetScenarios`,
  `api/internal/app/controllers/groups_test.go::Test_GroupsController_ShouldHandleCreateAndGetScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`
- id: server-generated UUID string, assigned at creation and stable thereafter — never
  supplied by the caller and never reused across groups, even for groups created with the
  same `name`
- name: the string given at creation, stored and returned **exactly as supplied** (no
  truncation or silent modification); must be non-empty after trimming leading/trailing
  whitespace, or creation fails with a validation error
- createdAt / updatedAt: timestamps set at creation (`updatedAt` currently always equal to
  `createdAt` — there is no update path yet), normalized to UTC and truncated to microsecond
  precision **before** persistence
  (verify: `api/internal/core/services/group/service_test.go::Test_Service_Create_ShouldHandleCreateScenarios`,
  subtest `ShouldReturnUTCMicrosecondTruncatedTimestamps_WhenGroupIsCreated` — asserted on the
  value returned by `Create` against a mock repository, before persistence). A subsequent
  fetch of the same group returns a byte-for-byte identical `createdAt` string after a real
  Firestore round trip (same offset/zone and sub-second precision, not just the same instant
  under different serializations); confirmed against the live Firestore emulator
  (`docs/specs/create-group/qa.md`, scenario `get-group-round-trip`).
- storage: persisted in the `groups` Firestore collection via the generic
  [Firestore storage engine](storage.md) (`internal/io/db/group_repository.go::NewGroupRepository`)

