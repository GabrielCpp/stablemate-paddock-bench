---
type: story
id: BENC-01KYX05M3J085WNA1JDT0XVC35
slug: group-membership
status: QA passed
---
# Story: Add and List Group Members

## Context

Once a group exists (`create-group`), a person adds the other people sharing the cost to it and
can see who is currently in it. This is a backend-only surface served entirely by the API
(`api/`) — there is no existing screen, legacy route, or OKF book node to cite, since the epic is
greenfield (`docs/epics/0001-groups-and-members/epic.md` notes `surface: missing`,
`legacySurface: none`) and `api/pkg/api/openapi.yaml` has no paths yet. Done means members can be
added to an existing group by its identifier and the current member list can be fetched back,
reflecting every member added.

## Acceptance Criteria

- Adding a member (by name) to an existing group succeeds.
- Listing the members of a group returns every member added to it, including ones added across
  multiple separate add requests.
- Adding the same member name to a group twice either adds them once (no duplicate entries) or
  is tracked as two distinct members — whichever the implementation chooses, the member list
  reflects it consistently rather than silently dropping or duplicating unpredictably.
- Adding a member without a name (or with an empty/whitespace-only name) fails with a clear
  client error, not a 500 or panic.
- Adding a member to a group identifier that does not exist fails with a clear not-found
  response, not a 500 or panic.
- Listing members of a group identifier that does not exist fails with a clear not-found
  response, not a 500 or panic.
- A newly created group with no members added yet returns an empty member list, not an error.
- End to end: a person can create a group, add several members to it, and list the group's
  members to see everyone they added.

## Implementation Status

- **Status**: QA passed
- **Review**: [docs/specs/group-membership/review.md](../../../../specs/group-membership/review.md)
