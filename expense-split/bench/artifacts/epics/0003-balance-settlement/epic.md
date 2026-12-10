---
type: epic
id: BENC-01KYX01VXVY93E0V51T7Q529DA
title: Balance Settlement
status: planned
---
# Epic: Balance Settlement

## Goal

A person can see, for each member of a group, whether they are owed money or owe it, with the
amounts summing to zero across the group. This is the payoff surface of the app — it's the
reason expenses get recorded in the first place — and it's the last epic because it's purely
derived from data the prior two epics create.

## Why this epic

`balance-settle` is a single bullet and a single cohesive computation: net position per member,
derived from the group's membership (`groups-and-members`) and its recorded expenses
(`expense-recording`). It has no sub-bullets to split and nothing else depends on it, so it is
its own epic and sits last in coding order.

## Method

Builds on the group/member and expense domain, services, and persistence from the two prior
epics. The settlement calculation itself (splitting each expense's cost across the group's
members and netting per-person totals) is new domain logic under
`api/internal/core/domain` / `api/internal/core/services`. Fidelity is judged against the
**running API**: start the server, create a group with members, record a set of expenses via the
prior epics' endpoints, then call the settlement endpoint and verify the reported balances are
internally consistent — not against the OpenAPI spec or source alone.

## Scope

| Seed | Behavior | Depends on |
|------|----------|------------|
| `balance-settle` | Per-member owed/owes balance for a group, summing to zero | `expense-recording` (expense-list) |

## Epic-level acceptance

- For a group with recorded expenses, the settlement endpoint returns a per-member balance
  (owed or owes, and an amount) for every member of the group.
- The signed balances across all members of a group sum to zero.
- A group with no recorded expenses returns a zero balance for every member (not an error).
- Requesting settlement for a nonexistent group fails clearly (not a 500/panic).

## Seeds

### balance-settle
- status: researched
- surface: missing (no settlement code exists; api/internal/core/domain, services, io/db, app/controllers are empty doc.go stubs; openapi.yaml has no paths)
- legacySurface: none — greenfield app, no prior implementation
- backing: none yet — needs new domain settlement logic (split each expense cost across group members, net per-person totals) reusing expense-recording's read model (expense-list) and groups-and-members' membership data; new endpoint (e.g. GET /groups/{id}/settlement)
- prerequisites: expense-list (must exist so there is expense data to settle against; groups-and-members for the member roster)
- sourceBullet: A person sees, for each member of the group, whether they are owed money or owe it, and the amounts add up to zero across the group.

Compute and expose, per group member, net balance (owed vs owes) derived from all recorded expenses, with balances summing to zero across the group.

## Stories

### balance-settlement
- title: Balance Settlement Endpoint
- id: BENC-01KYX0KQZJ1W3B35EVBW6602BA
- covers: balance-settle
- depends on: (none)
