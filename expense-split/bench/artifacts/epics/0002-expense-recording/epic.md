---
type: epic
id: BENC-01KYX01VMKFC10N8ST4YYBVBVC
title: Expense Recording
status: planned
---
# Epic: Expense Recording

## Goal

A person can record that someone paid an amount for the group, with a short description of what
it was for, and see every expense recorded against a group, newest first, with who paid and how
much. This is the data-entry and read surface that the balance settlement epic consumes.

## Why this epic

`expense-record` and `expense-list` are naturally one unit: recording an expense is useless
without a way to see it back, and listing reuses the exact same expense read model that recording
writes. Both bullets supersede nothing existing (this is the second epic in a greenfield build)
and both require the `groups-and-members` epic to ship first — an expense is always recorded
against a group, and its payer should be a group member.

## Method

Builds on the group/member domain and persistence established by `groups-and-members`
(`api/internal/core/domain`, `api/internal/core/services`, `api/internal/io/db`,
`api/internal/app/controllers`). Fidelity is judged against the **running API**: start the
server, create a group with members (from the prior epic's endpoints), then exercise the expense
endpoints — the live HTTP behavior is the source of truth, not the OpenAPI spec alone.

## Scope

| Seed | Behavior | Depends on |
|------|----------|------------|
| `expense-record` | Record that someone paid an amount for the group, with a description | `groups-and-members` (group-members) |
| `expense-list` | See every expense for a group, newest first, with payer and amount | `expense-record` |

## Epic-level acceptance

- An expense can be recorded against an existing group: payer, amount, and a short description.
- Recording an expense for a payer who is not a group member, or against a nonexistent group,
  fails clearly (not a 500/panic).
- Listing a group's expenses returns every expense recorded against it, ordered newest first,
  each showing who paid and how much.
- A newly recorded expense appears in the list immediately (no stale/caching gap).

## Seeds

### expense-record
- status: researched
- surface: missing (no expense code exists; api/internal/core/domain, services, io/db, app/controllers are empty doc.go stubs; openapi.yaml has no paths)
- legacySurface: none — greenfield app, no prior implementation
- backing: none yet — needs new domain Expense type (group id, payer member id, amount, description), service validating payer is a group-members member and group exists, repository (api/internal/io/db or storage), controller endpoint (e.g. POST /groups/{id}/expenses)
- prerequisites: group-members (payer must be validated against the group's member list; groups-and-members epic must ship first)
- sourceBullet: A person records that someone paid an amount for the group, with a short description of what it was for.

Record who paid, how much, and a short description against an existing group; reject unknown group or non-member payer clearly (400/404, not 500)

### expense-list
- status: researched
- surface: missing (no expense code exists; depends on expense-record's domain/service/storage/controller layers)
- legacySurface: none — greenfield app, no prior implementation
- backing: none yet — needs a list endpoint against the group created by group-create and populated by expense-record (e.g. GET /groups/{id}/expenses), ordered newest-first by creation time, must 404 cleanly for unknown group id
- prerequisites: expense-record (must exist so there is expense data to list; reuses its read model)
- sourceBullet: A person sees every expense recorded against a group, newest first, with who paid and how much.

List all expenses recorded against a group, newest first, each showing payer and amount; reuses expense-record's read model; empty/unknown group handled clearly

## Stories

### expense-record
- title: Record an expense against a group
- id: BENC-01KYX0D54HVC36NYC0JJ33WR54
- covers: expense-record
- depends on: (none)

### expense-list
- title: List a group's expenses newest-first
- id: BENC-01KYX0D5FR0Z0FWH31XRVF3QT0
- covers: expense-list
- depends on: expense-record
