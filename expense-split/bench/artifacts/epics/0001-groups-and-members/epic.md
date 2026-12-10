---
type: epic
id: BENC-01KYX01SPSAXA9WZSQF08WPNKN
title: Groups and Membership
status: planned
---
# Epic: Groups and Membership

## Goal

A person can start a named group for a shared cost, add the other people sharing that cost to
it, and see who is currently in the group. This is the foundation surface: every later epic
(expense recording, balance settlement) operates against an existing group and its member list,
so this epic must ship first.

## Why this epic

The backlog's first two bullets (`group-create`, `group-members`) are the only way any other
bullet becomes actionable — an expense can't be recorded against a group that doesn't exist, and
a balance can't be computed without knowing who the members are. Grouping them together (rather
than splitting create/list into separate epics) keeps the epic cohesive: "manage a group and its
membership" is one shippable unit, and there is no useful intermediate state where a group exists
with no way to add or see members.

## Method

The API (`api/`) is a hexagonal Go service — `api/internal/core/domain`,
`api/internal/core/services`, `api/internal/io/db` (or `storage`), and
`api/internal/app/controllers` are scaffolded as empty `doc.go` stubs today, with an empty
OpenAPI spec at `api/pkg/api/openapi.yaml` and no group/expense/balance code anywhere in the
repo yet — this epic is greenfield. Fidelity is judged against the **running API** (start the
server, exercise the endpoints), not just against the OpenAPI spec or source templates: a story
is only done when the live HTTP behavior matches its acceptance criteria.

## Scope

| Seed | Behavior | Depends on |
|------|----------|------------|
| `group-create` | Start a group for a shared cost, give it a name | — |
| `group-members` | Add people to a group; see who is in it | `group-create` |

## Epic-level acceptance

- A group can be created via the API with a name and gets a stable identifier.
- Members can be added to an existing group by that identifier.
- The current member list of a group can be retrieved and reflects every member added.
- Attempting to add members to, or list members of, a group that doesn't exist fails clearly
  (not a 500/panic).

## Seeds

### group-create
- status: researched
- surface: missing (no group code exists; api/internal/core/domain, services, io/db, app/controllers are empty doc.go stubs)
- legacySurface: none — greenfield app, no prior implementation; openapi.yaml has no paths yet
- backing: none yet — needs new domain Group type, service, repository (api/internal/io/db or storage), and controller endpoint (e.g. POST /groups)
- prerequisites: none
- sourceBullet: A person starts a group for a shared cost and gives it a name.

Create a group resource with a name and stable identifier; API is the sole writer of stored data

### group-members
- status: researched
- surface: missing (no member code exists; depends on group-create's domain/service/storage/controller layers)
- legacySurface: none — greenfield app, no prior implementation
- backing: none yet — needs member add/list endpoints against the group created by group-create (e.g. POST /groups/{id}/members, GET /groups/{id}/members), must 404/400 cleanly for unknown group id
- prerequisites: group-create (a group must exist before members can be added to or listed from it)
- sourceBullet: A person adds the other people sharing the cost to a group, and sees who is in it.

Add members to an existing group and list current membership

## Stories

### create-group
- title: Create a Group
- id: BENC-01KYX05KRQ42N45YNQ74MMBMDQ
- covers: group-create
- depends on: (none)

### group-membership
- title: Add and List Group Members
- id: BENC-01KYX05M3J085WNA1JDT0XVC35
- covers: group-members
- depends on: create-group
