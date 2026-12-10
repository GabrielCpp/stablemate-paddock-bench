---
type: rpc
slug: list-policies
title: list-policies
---
# list-policies

ListPolicies answers every stored [SLA policy](../concepts/sla-policy.md), sorted by category and
then by priority, so a staff member sees the targets the desk works to. The request carries no
field. A fresh stack holds the five policies the seed creates, and a policy an admin
[upserts](upsert-policy.md) joins the list.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/ListPolicies
- streaming: unary
- fixture: none, because the call reads the policies the seed creates
- does:
  - answers the seeded `access`/`high` policy first, because the list is sorted by category and then by priority
- verify: grpc_status(code="OK")
- verify: json_path(path="policies[0].category", equals="access")
- verify: json_path(path="policies[0].priority", equals="high")
- verify: json_path(path="policies[0].firstResponseMinutes", equals=30)
- verify: json_path(path="policies[0].resolutionMinutes", equals=240)
- verify: json_path(path="policies[0].notifyTeamLead", equals=True)
- verify: json_path(path="policies[0].raisePriority", equals=True)
- arrange: no_body()
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- request:
  - body: `ListPoliciesRequest`, an empty message
  - notes: the `authorization` metadata carries `Bearer <token>` for an agent or an admin
- response:
  - body: `ListPoliciesResponse` with `policies`, a list of `Policy` messages
  - field: `policies[].category`, `policies[].priority`, `policies[].firstResponseMinutes`, `policies[].resolutionMinutes`, `policies[].notifyTeamLead`, `policies[].raisePriority`
  - notes: the list is sorted by the stored key, which orders it by category and then by priority as text
- status: UNAUTHENTICATED when the call carries no `authorization` metadata
- verify: grpc_status(code="UNAUTHENTICATED")
- arrange: no_body()
- auth: PERMISSION_DENIED when the caller is a customer
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: no_body()
- arrange: header(name="authorization", value="Bearer $CUSTOMER_TOKEN")
- code: `repo://zeta/sla/server/server.go::ListPolicies` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::ListPolicies` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::Policies` @f0fdf89875ed
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA policy](../concepts/sla-policy.md)
