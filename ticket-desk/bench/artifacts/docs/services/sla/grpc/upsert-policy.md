---
type: rpc
slug: upsert-policy
title: upsert-policy
---
# upsert-policy

UpsertPolicy stores the [SLA policy](../concepts/sla-policy.md) of one category and one priority,
replacing the one stored for that pair. Only an admin may call it. The new targets apply to the
timers of tickets created afterwards and to the timers a later category or priority change
retargets. Timers already running keep their targets.

The claims below work on the `hardware`/`critical` pair, which the seed leaves without a policy.
The first stores the smallest targets the service takes. The second replaces them with 15 and
120 minutes and both flags set, the same targets and flags `hardware`/`critical` tickets get from
the `network`/`critical` fallback, so the pair behaves as it did before the page ran. The
refusals after them change nothing.

The service checks the caller's role before it checks the policy, so an agent is refused even
when the policy is valid. It then checks, in order:

1. The category is one of `hardware`, `software`, `access`, `network` or `other`, and the priority
   is one of `low`, `normal`, `high` or `critical`. Otherwise the call ends with
   `INVALID_ARGUMENT` and the message `unknown category or priority`.
2. `first_response_minutes` is at least 1 and `resolution_minutes` is at least
   `first_response_minutes`. Otherwise the call ends with `INVALID_ARGUMENT` and the message
   `resolution must be at least the first response and both positive`.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/UpsertPolicy
- streaming: unary
- request:
  - body: `UpsertPolicyRequest` with `policy`, a `Policy` message holding all six fields
  - notes: the `authorization` metadata carries `Bearer <token>` for an admin
- response:
  - body: the stored `Policy`, with the same six fields
- fixture: none, because the claims create the `hardware`/`critical` policy they change
- does: stores a policy whose first response is 1 minute and whose resolution equals it, the smallest targets the service takes
- verify: grpc_status(code="OK")
- verify: json_path(path="category", equals="hardware")
- verify: json_path(path="priority", equals="critical")
- verify: json_path(path="firstResponseMinutes", equals=1)
- verify: json_path(path="resolutionMinutes", equals=1)
- arrange: body(field="policy.category", value="hardware")
- arrange: body(field="policy.priority", value="critical")
- arrange: body(field="policy.first_response_minutes", value=1)
- arrange: body(field="policy.resolution_minutes", value=1)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- does: replaces the stored `hardware`/`critical` policy and answers the new targets and both flags
- verify: grpc_status(code="OK")
- verify: json_path(path="category", equals="hardware")
- verify: json_path(path="priority", equals="critical")
- verify: json_path(path="firstResponseMinutes", equals=15)
- verify: json_path(path="resolutionMinutes", equals=120)
- verify: json_path(path="notifyTeamLead", equals=True)
- verify: json_path(path="raisePriority", equals=True)
- arrange: body(field="policy.category", value="hardware")
- arrange: body(field="policy.priority", value="critical")
- arrange: body(field="policy.first_response_minutes", value=15)
- arrange: body(field="policy.resolution_minutes", value=120)
- arrange: body(field="policy.notify_team_lead", value=True)
- arrange: body(field="policy.raise_priority", value=True)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- errors: INVALID_ARGUMENT when the category is not one of the five categories
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: body(field="policy.category", value="printer")
- arrange: body(field="policy.priority", value="critical")
- arrange: body(field="policy.first_response_minutes", value=15)
- arrange: body(field="policy.resolution_minutes", value=120)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- errors: INVALID_ARGUMENT when the priority is not one of the four priorities
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: body(field="policy.category", value="hardware")
- arrange: body(field="policy.priority", value="urgent")
- arrange: body(field="policy.first_response_minutes", value=15)
- arrange: body(field="policy.resolution_minutes", value=120)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- errors: INVALID_ARGUMENT when `first_response_minutes` is 0, one below the smallest target
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: body(field="policy.category", value="hardware")
- arrange: body(field="policy.priority", value="critical")
- arrange: body(field="policy.first_response_minutes", value=0)
- arrange: body(field="policy.resolution_minutes", value=120)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- errors: INVALID_ARGUMENT when `resolution_minutes` is one below `first_response_minutes`
- verify: grpc_status(code="INVALID_ARGUMENT")
- arrange: body(field="policy.category", value="hardware")
- arrange: body(field="policy.priority", value="critical")
- arrange: body(field="policy.first_response_minutes", value=15)
- arrange: body(field="policy.resolution_minutes", value=14)
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- auth: PERMISSION_DENIED when the caller is an agent, even for a valid policy
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: body(field="policy.category", value="hardware")
- arrange: body(field="policy.priority", value="critical")
- arrange: body(field="policy.first_response_minutes", value=15)
- arrange: body(field="policy.resolution_minutes", value=120)
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- code: `repo://zeta/sla/server/server.go::UpsertPolicy` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::UpsertPolicy` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::PutPolicy` @f0fdf89875ed
- code: `repo://zeta/sla/domain/timer.go::NewPolicy` @df4feb48c710
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA policy](../concepts/sla-policy.md)
