---
type: rpc
slug: get-policy
title: get-policy
---
# get-policy

GetPolicy answers the [SLA policy](../concepts/sla-policy.md) stored for one category and one
priority. It answers only a stored pair. It does not fall back to the policy a ticket of that pair
would get, so a pair with no policy of its own ends with `NOT_FOUND` even though its tickets still
run timers.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/GetPolicy
- streaming: unary
- fixture: none, because the call reads the policies the seed creates
- does:
  - answers the seeded `access`/`high` policy with its targets and both flags
- verify: grpc_status(code="OK")
- verify: json_path(path="category", equals="access")
- verify: json_path(path="priority", equals="high")
- verify: json_path(path="firstResponseMinutes", equals=30)
- verify: json_path(path="resolutionMinutes", equals=240)
- verify: json_path(path="notifyTeamLead", equals=True)
- verify: json_path(path="raisePriority", equals=True)
- arrange: body(field="category", value="access")
- arrange: body(field="priority", value="high")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- request:
  - body: `GetPolicyRequest` with `category` and `priority`, both lower-case text such as `access` and `high`
  - notes: the `authorization` metadata carries `Bearer <token>` for an agent or an admin
- response:
  - body: `Policy` with `category`, `priority`, `firstResponseMinutes`, `resolutionMinutes`, `notifyTeamLead` and `raisePriority`
- status: NOT_FOUND when no policy is stored for the pair, even though `hardware`/`high` tickets fall back to the `access`/`high` policy
- verify: grpc_status(code="NOT_FOUND")
- arrange: body(field="category", value="hardware")
- arrange: body(field="priority", value="high")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- status: UNAUTHENTICATED when the bearer token is not one the identity provider signed
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: body(field="category", value="access")
- arrange: body(field="priority", value="high")
- arrange: header(name="authorization", value="Bearer not-a-signed-token")
- auth: PERMISSION_DENIED when the caller is a customer
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: body(field="category", value="access")
- arrange: body(field="priority", value="high")
- arrange: header(name="authorization", value="Bearer $CUSTOMER_TOKEN")
- code: `repo://zeta/sla/server/server.go::GetPolicy` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::GetPolicy` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::Policy` @f0fdf89875ed
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA policy](../concepts/sla-policy.md)
