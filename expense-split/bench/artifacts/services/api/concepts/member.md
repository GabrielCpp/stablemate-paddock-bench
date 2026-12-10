---
type: concept
slug: member
title: member
---
# member

A person belonging to a [group](group.md), scoped to that group's `groupId`. Members are added
via the [add-member](../http/api.md#add-member) endpoint and the current membership of a group is
read back via the [list-members](../http/api.md#list-members) endpoint; the concept is also used
by [create-expense](../http/api.md#create-expense) to validate that an expense's payer belongs to
the target group.

- code: `api/internal/core/domain/models.go::Member`
- verify: `api/internal/core/services/member/service_test.go::Test_Service_Add_ShouldHandleAddScenarios`,
  `api/internal/core/services/member/service_test.go::Test_Service_List_ShouldHandleListScenarios`,
  `api/internal/core/services/member/service_test.go::Test_Service_IsMember_ShouldHandleLookupScenarios`,
  `api/internal/app/controllers/members_test.go::Test_MembersController_ShouldHandleAddMemberScenarios`,
  `api/internal/app/controllers/members_test.go::Test_MembersController_ShouldHandleListMembersScenarios`,
  `api/internal/app/server_integration_test.go::TestIntegration_MemberEndpoints_ShouldHandleAddAndListScenarios`
- id: server-generated UUID string, assigned when the member is added and stable thereafter —
  never supplied by the caller
- groupId: the id of the [group](group.md) the member belongs to; the target group must exist,
  or adding fails with a `404`
- name: the string given when adding the member, stored and returned **exactly as supplied**
  (no truncation or silent modification); must be non-empty after trimming leading/trailing
  whitespace, or adding fails with a validation error
- createdAt / updatedAt: timestamps set when the member is added (`updatedAt` currently always
  equal to `createdAt` — there is no update path yet)
- storage: persisted in the `members` Firestore collection via the generic
  [Firestore storage engine](storage.md) (`internal/io/db/member_repository.go::NewMemberRepository`)
- membership: `IsMember(groupId, memberId)` reports whether `memberId` identifies a member of
  `groupId` — `false` both when the member does not exist and when it belongs to a different
  group; used by [create-expense](../http/api.md#create-expense) to validate the payer
- listing: `List(groupId)` returns every member persisted for `groupId`, confirming the group
  exists first (fails the same way `Add` does when it doesn't); a group with no members added yet
  returns an empty list, not an error
