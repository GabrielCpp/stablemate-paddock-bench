---
type: server
slug: api
title: expense-split API
---
# expense-split API

The expense-split backend: an HTTP JSON API, backed by Firestore, that owns creation and
retrieval of groups, adding members to a group, and recording expenses against a group. It is
the sole writer of application data — there is no legacy surface and no other client of the
data store.

- code: `api/internal/app/server.go::Server`, `api/internal/app/server.go::NewServer`, `api/cmd/server/main.go::main`, `qa/steps/erej-group-body.json`, `qa/steps/erej-group-id.txt`, `qa/steps/erej-member-body.json`, `qa/steps/erej-payer-id.txt`, `qa/steps/erej-description.txt`, `qa/steps/erej-expense-body.json`
- openapi: [expense-split API](../openapi.md)
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`
- errors: every endpoint reports failures as an [HTTP problem error](../concepts/http-errors.md)

## Wiring

`main` builds a `Container` (dependency injection root: infrastructure -> repository ->
service -> controller -> `Server`) from process-environment `Settings`, then runs the composed
`Server` behind the generated router. `Container.Close` releases the Firestore client and
flushes the logger on shutdown. `internal/app/auth` exists as a package (Firebase auth
middleware/context helpers) but is not yet wired into any endpoint.

- code: `api/internal/app/container.go::Container`, `api/internal/app/container.go::NewContainer`, `api/internal/app/container.go::(*Container).Close`, `api/internal/app/container.go::newLogger`, `api/internal/app/auth/doc.go`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

### Settings

- `Settings` holds env-driven configuration read once at boot by `LoadSettings`: `Stage`
  (`STAGE`, default `local`), `HTTPPort` (`PORT`, default `18080`), `FirebaseProjectID`
  (`FIREBASE_PROJECT_ID`, no default — `NewContainer` falls back to the local emulator project
  id `expense-split-local` when empty). `getEnv` is the shared "env var or fallback" helper
  `LoadSettings` uses for `Stage`/`HTTPPort`.
- code: `api/internal/app/settings.go::Settings`, `api/internal/app/settings.go::LoadSettings`, `api/internal/app/settings.go::getEnv`
- verify: `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

## Tooling

Repo-level configuration that supports building and testing this service but has no runtime
behavior of its own: `.mockery.yaml` generates the `GroupsService`/`MembersService`/
`ExpensesService`/`SettlementService`/`Repository`/`GroupRepository`/`MembershipChecker`/
[settlement](../concepts/settlement.md)'s own `GroupRepository`/`MemberRepository`/
`ExpenseRepository` test doubles used by the controller and service unit tests
(`make generate-mocks`); `.agents/agents.mk` and
`agents.yml` configure the `farrier`/`stablemate` agent tooling (skill packs, workflows) used to
build this service, not the service itself; `qa-stack.yml` configures the QA runner's Firestore
emulator process (boot command, health check, reuse policy) that backs the integration tests.

- code: `api/.mockery.yaml`, `.agents/agents.mk`, `agents.yml`, `qa-stack.yml`

## Endpoints

### create-group
- method: `POST`
- path: `/groups`
- does:
  - net: validate `name` is non-empty after trimming whitespace; on failure, respond `400`
    (problem+json) with a validation error naming the `name` field
  - net: persist a new [group](../concepts/group.md) with a freshly generated UUID `id`,
    the given `name` **exactly as supplied** (no trimming of the stored value), and
    `createdAt`/`updatedAt` timestamps
  - net: respond `201` with the created group (`id`, `name`, `createdAt`, `updatedAt`)
  - net: two requests with the same `name` each get their own distinct `id`
- code: `api/internal/app/server.go::(*Server).CreateGroup`, `api/internal/app/controllers/doc.go`, `api/internal/app/controllers/groups.go::GroupsController`, `api/internal/app/controllers/groups.go::GroupsService`, `api/internal/app/controllers/groups.go::NewGroupsController`, `api/internal/app/controllers/groups.go::(*GroupsController).createGroup`, `api/internal/app/controllers/groups.go::(*GroupsController).CreateGroup`, `api/internal/app/controllers/groups.go::domainToAPIGroup`, `api/internal/app/controllers/groups.go::writeJSON`, `api/internal/core/services/group/service.go::(*Service).Create`, `api/internal/testenv/builders/group_test_helpers.go::BuildGroup`, `qa/steps/cgs-create-body.json`, `qa/steps/cgs-group-id.txt`, `qa/steps/cgs-name.txt`, `qa/steps/cgs-persist-body.json`, `qa/steps/cgd-first-body.json`, `qa/steps/cgd-name.txt`, `qa/steps/cgd-second-body.json`
- openapi: `CreateGroup`
- verify: `api/internal/core/services/group/service_test.go::Test_Service_Create_ShouldHandleCreateScenarios`,
  `api/internal/app/controllers/groups_test.go::Test_GroupsController_ShouldHandleCreateAndGetScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`,
  `api/internal/testenv/builders/group_test_helpers.go::BuildGroup`

### get-group
- method: `GET`
- path: `/groups/{id}`
- does:
  - net: look up the [group](../concepts/group.md) by `id`
  - net: on no match, respond `404` (problem+json) naming the group as not found
  - net: on match, respond `200` with the group (`id`, `name`, `createdAt`, `updatedAt`)
- code: `api/internal/app/server.go::(*Server).GetGroup`, `api/internal/app/controllers/groups.go::(*GroupsController).getGroup`, `api/internal/app/controllers/groups.go::(*GroupsController).GetGroup`, `api/internal/core/services/group/service.go::(*Service).Get`, `api/internal/core/services/group/service.go::NewService`, `api/internal/core/services/group/service.go::Repository`, `api/internal/core/services/group/service.go::Service`, `api/internal/core/services/doc.go`, `qa/steps/ggrt-create-body.json`, `qa/steps/ggrt-fetch-body.json`, `qa/steps/ggrt-group-id.txt`, `qa/steps/ggrt-name.txt`
- openapi: `GetGroup`
- verify: `api/internal/core/services/group/service_test.go::Test_Service_Get_ShouldHandleGetScenarios`,
  `api/internal/app/controllers/groups_test.go::Test_GroupsController_ShouldHandleCreateAndGetScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios`

### add-member
- method: `POST`
- path: `/groups/{groupId}/members`
- does:
  - net: validate `name` is non-empty after trimming whitespace; on failure, respond `400`
    (problem+json) with a validation error naming the `name` field
  - net: look up the group by `groupId`; on no match, respond `404` (problem+json) naming
    the group as not found
  - net: persist a new [member](../concepts/member.md) with a freshly generated UUID `id`,
    the given `groupId`, `name` **exactly as supplied** (no trimming of the stored value),
    and `createdAt`/`updatedAt` timestamps
  - net: respond `201` with the created member (`id`, `groupId`, `name`, `createdAt`,
    `updatedAt`)
- code: `api/internal/app/server.go::(*Server).AddMember`, `api/internal/app/controllers/members.go::MembersController`, `api/internal/app/controllers/members.go::MembersService`, `api/internal/app/controllers/members.go::NewMembersController`, `api/internal/app/controllers/members.go::(*MembersController).AddMember`, `api/internal/app/controllers/members.go::(*MembersController).addMember`, `api/internal/app/controllers/members.go::domainToAPIMember`, `api/internal/core/services/member/service.go::Service`, `api/internal/core/services/member/service.go::Repository`, `api/internal/core/services/member/service.go::GroupRepository`, `api/internal/core/services/member/service.go::NewService`, `api/internal/core/services/member/service.go::(*Service).Add`, `api/internal/core/services/member/service.go::(*Service).IsMember`, `api/internal/testenv/builders/member_test_helpers.go::BuildMember`, `qa/steps/ams-group-body.json`, `qa/steps/ams-group-id.txt`, `qa/steps/ams-member-body.json`, `qa/steps/ams-member-id.txt`, `qa/steps/ams-member-name.txt`, `qa/steps/amer-group-body.json`
- openapi: `AddMember`
- verify: `api/internal/core/services/member/service_test.go::Test_Service_Add_ShouldHandleAddScenarios`,
  `api/internal/app/controllers/members_test.go::Test_MembersController_ShouldHandleAddMemberScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_MemberEndpoints_ShouldHandleAddAndListScenarios`

### create-expense
- method: `POST`
- path: `/groups/{groupId}/expenses`
- does:
  - net: validate `payerId` is non-empty, `amountCents` is a positive integer, and
    `description` is non-empty after trimming whitespace; on failure, respond `400`
    (problem+json) with a validation error naming only the field(s) that actually failed
    (each of `payerId`, `amountCents`, `description` is checked independently, so e.g. an
    invalid `amountCents` with a valid `payerId` and `description` names only `amountCents`)
  - net: look up the group by `groupId`; on no match, respond `404` (problem+json) naming
    the group as not found
  - net: confirm `payerId` identifies a [member](../concepts/member.md) of that group via
    the member service's `IsMember` check; on no match, respond `404` (problem+json)
    naming the payer as not found
  - net: persist a new [expense](../concepts/expense.md) with a freshly generated UUID
    `id`, the given `groupId`, `payerId`, `amountCents`, `description` **exactly as
    supplied** (no trimming of the stored value), and `createdAt`/`updatedAt` timestamps
  - net: respond `201` with the created expense (`id`, `groupId`, `payerId`,
    `amountCents`, `description`, `createdAt`, `updatedAt`)
- code: `api/internal/app/server.go::(*Server).CreateExpense`, `api/internal/app/controllers/expenses.go::ExpensesController`, `api/internal/app/controllers/expenses.go::ExpensesService`, `api/internal/app/controllers/expenses.go::NewExpensesController`, `api/internal/app/controllers/expenses.go::(*ExpensesController).CreateExpense`, `api/internal/app/controllers/expenses.go::(*ExpensesController).createExpense`, `api/internal/app/controllers/expenses.go::domainToAPIExpense`, `api/internal/core/services/expense/service.go::Service`, `api/internal/core/services/expense/service.go::Repository`, `api/internal/core/services/expense/service.go::GroupRepository`, `api/internal/core/services/expense/service.go::MembershipChecker`, `api/internal/core/services/expense/service.go::NewService`, `api/internal/core/services/expense/service.go::(*Service).Create`, `api/internal/core/services/expense/service.go::ValidationError`, `api/internal/core/services/expense/service.go::(*ValidationError).Error`, `api/internal/core/services/expense/service.go::(*ValidationError).Unwrap`, `api/internal/core/services/expense/service.go::invalidExpenseFields`, `api/internal/testenv/builders/expense_test_helpers.go::BuildExpense`, `qa/steps/ces-description.txt`, `qa/steps/ces-expense-body.json`, `qa/steps/ces-group-body.json`, `qa/steps/ces-group-id.txt`, `qa/steps/ces-member-body.json`, `qa/steps/ces-member-id.txt`, `qa/steps/cepnm-other-group-body.json`, `qa/steps/cepnm-other-member-body.json`, `qa/steps/cepnm-outsider-id.txt`, `qa/steps/cepnm-target-group-body.json`, `qa/steps/cepnm-target-group-id.txt`, `qa/steps/ceia-group-body.json`, `qa/steps/ceia-group-id.txt`, `qa/steps/ceia-member-body.json`, `qa/steps/ceia-payer-id.txt`, `qa/steps/cemd-group-body.json`, `qa/steps/cemd-group-id.txt`, `qa/steps/cemd-member-body.json`, `qa/steps/cemd-payer-id.txt`
- openapi: `CreateExpense`
- verify: `api/internal/core/services/expense/service_test.go::Test_Service_Create_ShouldHandleCreateScenarios`,
  `api/internal/app/controllers/expenses_test.go::Test_ExpensesController_ShouldHandleCreateExpenseScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_ExpenseRecording_ShouldHandleEndToEndScenarios`

### get-settlement
- method: `GET`
- path: `/groups/{groupId}/settlement`
- does:
  - net: look up the group by `groupId`; on no match, respond `404` (problem+json) naming
    the group as not found
  - net: compute a [settlement](../concepts/settlement.md) — one balance per current member of
    the group, from that group's current membership and every expense recorded against it
  - net: respond `200` with the array of balances (`memberId`, `groupId`, `amountCents`,
    `owed`), one entry per current member, in no guaranteed order
  - net: a group with members but no recorded expenses returns a zero `amountCents`, `owed:
    true` balance for every member, not an error
  - net: the signed balances (positive when `owed`, negative otherwise) always sum to zero
- code: `api/internal/app/server.go::(*Server).GetSettlement`, `api/internal/app/controllers/settlement.go::SettlementController`, `api/internal/app/controllers/settlement.go::SettlementService`, `api/internal/app/controllers/settlement.go::NewSettlementController`, `api/internal/app/controllers/settlement.go::(*SettlementController).GetSettlement`, `api/internal/app/controllers/settlement.go::(*SettlementController).getSettlement`, `api/internal/app/controllers/settlement.go::domainToAPIBalances`
- openapi: `GetSettlement`
- verify: `api/internal/core/services/settlement/service_test.go::Test_Service_Settle_ShouldHandleSettleScenarios`,
  `api/internal/app/controllers/settlement_test.go::Test_SettlementController_ShouldHandleGetSettlementScenarios`

### list-members
- method: `GET`
- path: `/groups/{groupId}/members`
- does:
  - net: look up the group by `groupId`; on no match, respond `404` (problem+json) naming
    the group as not found
  - net: respond `200` with the array of every [member](../concepts/member.md) persisted for
    that group (`id`, `groupId`, `name`, `createdAt`, `updatedAt`), in no guaranteed order
  - net: a group with no members added yet returns an empty array, not an error
- code: `api/internal/app/server.go::(*Server).ListMembers`, `api/internal/app/controllers/members.go::(*MembersController).ListMembers`, `api/internal/app/controllers/members.go::(*MembersController).listMembers`, `api/internal/app/controllers/members.go::domainToAPIMembers`, `api/internal/core/services/member/service.go::(*Service).List`
- openapi: `ListMembers`
- verify: `api/internal/core/services/member/service_test.go::Test_Service_List_ShouldHandleListScenarios`,
  `api/internal/app/controllers/members_test.go::Test_MembersController_ShouldHandleListMembersScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_MemberEndpoints_ShouldHandleAddAndListScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_ExpenseRecording_ShouldHandleEndToEndScenarios`
