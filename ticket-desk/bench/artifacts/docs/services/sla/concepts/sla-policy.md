---
type: concept
slug: sla-policy
title: SLA policy
---
# SLA policy

An SLA policy sets the targets for the tickets of one category and one priority. Admins edit it
through [UpsertPolicy](../grpc/upsert-policy.md) and [DeletePolicy](../grpc/delete-policy.md).
Staff read it through [ListPolicies](../grpc/list-policies.md) and
[GetPolicy](../grpc/get-policy.md). A new ticket's [timers](sla-timer.md) take their targets from
the policy that matches it, and a change of category or priority retargets them, as
[timer lifecycle](timer-lifecycle.md) explains. A policy's `raise_priority` flag decides whether a
breach [escalates](escalation.md) the ticket.

## Fields

- `category`: one of `hardware`, `software`, `access`, `network` or `other`.
- `priority`: one of `low`, `normal`, `high` or `critical`.
- `first_response_minutes`: the response target in business minutes. It is at least 1.
- `resolution_minutes`: the resolution target in business minutes. It is at least
  `first_response_minutes`.
- `notify_team_lead`: stored and answered back. No process of this service reads it.
- `raise_priority`: when true, the first breach of a ticket under this policy raises the
  ticket's priority one step.

One policy exists per category and priority pair. Upserting a pair that exists replaces it.
The store also keeps a version that counts the upserts of the pair, the subject of the last
editor and the time of the last edit. No rpc answers those three.

## Which policy a ticket gets

The service picks the policy for a ticket's category and priority in three steps:

1. The policy stored for exactly that category and priority.
2. Otherwise, the first stored policy of the same priority, with the policies sorted by category.
3. Otherwise, a default of 480 first-response minutes and 2400 resolution minutes, with
   `notify_team_lead` true and `raise_priority` false.

So a `normal` ticket of the `access` category, which has no policy of its own, gets the
`hardware`/`normal` policy. [GetPolicy](../grpc/get-policy.md) applies none of this fallback: it
answers only a stored pair.

## Seeded policies

The seed creates five policies, each with `notify_team_lead` and `raise_priority` true. It skips a
pair that already exists.

| category | priority | first response | resolution |
| --- | --- | --- | --- |
| `access` | `high` | 30 | 240 |
| `hardware` | `normal` | 120 | 960 |
| `network` | `critical` | 15 | 120 |
| `other` | `low` | 480 | 2400 |
| `software` | `normal` | 120 | 960 |

- code: `repo://zeta/sla/domain/timer.go::Resolve` @df4feb48c710
- code: `repo://zeta/sla/domain/timer.go::NewPolicy` @df4feb48c710
