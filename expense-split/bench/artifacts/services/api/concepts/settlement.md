---
type: concept
slug: settlement
title: settlement
---
# settlement

A group's net balances: for every current [member](member.md) of a [group](group.md), whether
they are owed money or owe it, and how much, computed from the group's current membership and
every [expense](expense.md) recorded against it. Produced on demand by the
[get-settlement](../http/api.md#get-settlement) endpoint — settlement is not persisted; it is
recomputed from scratch on every call.

- code: `api/internal/core/domain/models.go::Balance`, `api/internal/core/services/settlement/service.go::Service`, `api/internal/core/services/settlement/service.go::NewService`, `api/internal/core/services/settlement/service.go::(*Service).Settle`, `api/internal/core/services/settlement/service.go::GroupRepository`, `api/internal/core/services/settlement/service.go::MemberRepository`, `api/internal/core/services/settlement/service.go::ExpenseRepository`
- verify: `api/internal/core/services/settlement/service_test.go::Test_Service_Settle_ShouldHandleSettleScenarios`,
  `api/internal/app/controllers/settlement_test.go::Test_SettlementController_ShouldHandleGetSettlementScenarios`

## Fields (per member)

- memberId: the id of the [member](member.md) this balance is for
- groupId: the id of the group being settled
- amountCents: the balance magnitude in integer cents; always non-negative — the sign is
  carried by `owed`, not by this field
- owed: `true` when the member is owed money (they paid more than their even share across all
  recorded expenses), `false` when the member owes money

## The even-split rule

Settlement is computed fresh from the group's current membership and its full expense history
— it does not depend on when a member was added relative to any given expense.

- net: for each recorded expense, split its `amountCents` evenly across **every current
  member** of the group (not just members that existed when the expense was recorded); a
  member's balance is the sum of what they paid across all recorded expenses (as payer) minus
  the sum of their even share of every expense
- net: all computation is done in integer cents — each expense's `amountCents` is divided by
  the current member count using integer division, giving each member that base share
- net: any leftover cents (`amountCents` modulo member count) are assigned one cent apiece, in
  the group's member order (current members sorted by `createdAt` ascending, ties broken by
  `id` — there is no explicit sequence field on a member), starting from the expense's payer
  and wrapping around
- net: a member's signed net is `paid - share`; a non-negative net reports `owed: true` with
  that amount, a negative net reports `owed: false` with the absolute value — so the signed
  balances across all members of a settlement always sum to zero
- net: a group with members but no recorded expenses returns a zero balance (`owed: true`,
  `amountCents: 0`) for every member
- net: a group with no members returns an empty balance list
- code: `api/internal/core/services/settlement/service.go::(*Service).Settle`
- verify: `api/internal/core/services/settlement/service_test.go::Test_Service_Settle_ShouldHandleSettleScenarios`
