---
type: concept
slug: expense
title: expense
---
# expense

An amount paid by a [member](member.md) on behalf of a [group](group.md), with a short
description of what it was for. Consumed by the
[create-expense](../http/api.md#create-expense) endpoint.

- code: `api/internal/core/domain/models.go::Expense`
- verify: `api/internal/core/services/expense/service_test.go::Test_Service_Create_ShouldHandleCreateScenarios`,
  `api/internal/app/controllers/expenses_test.go::Test_ExpensesController_ShouldHandleCreateExpenseScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_ExpenseRecording_ShouldHandleEndToEndScenarios`
- id: server-generated UUID string, assigned when the expense is recorded and stable
  thereafter — never supplied by the caller
- groupId: the id of the [group](group.md) the expense is recorded against; the target group
  must exist, or recording fails with a `404`
- payerId: the id of the [member](member.md) who paid; must identify a member of `groupId`, or
  recording fails with a `404`
- amountCents: the paid amount in integer cents; must be a positive integer, or recording fails
  with a validation error naming the `amountCents` field (zero, negative, and non-numeric
  amounts are all rejected)
- description: the string given when recording the expense, stored and returned **exactly as
  supplied** (no truncation or silent modification); must be non-empty after trimming
  leading/trailing whitespace, or recording fails with a validation error naming the
  `description` field
- validation errors name only the field(s) that actually failed — `payerId`, `amountCents`, and
  `description` are each checked independently
  (`api/internal/core/services/expense/service.go::invalidExpenseFields`), never all three
  regardless of which were valid
- createdAt / updatedAt: timestamps set when the expense is recorded (`updatedAt` currently
  always equal to `createdAt` — there is no update path yet)
- storage: persisted in the `expenses` Firestore collection via the generic
  [Firestore storage engine](storage.md) (`internal/io/db/expense_repository.go::NewExpenseRepository`)
