---
type: rpc
slug: delete-policy
title: delete-policy
---
# delete-policy

DeletePolicy removes the [SLA policy](../concepts/sla-policy.md) stored for one category and one
priority. Only an admin may call it. Tickets of that pair then fall back to the first policy of
the same priority, and running timers keep their targets. The reply is an empty message.

The claims below run in order on the `access`/`low` policy that the
[access/low policy](../fixtures/sla-access-low-policy.md) fixture stores. The second claim deletes
the pair again after the first claim deleted it.

- server: [SLA service](sla-service.md)
- name: sla.v1.SlaService/DeletePolicy
- streaming: unary
- does:
  - deletes the stored `access`/`low` policy and answers an empty message
- verify: grpc_status(code="OK")
- verify: json_path(path="category", absent=True)
- fixture: sla-access-low-policy
- arrange: body(field="category", value="access")
- arrange: body(field="priority", value="low")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- request:
  - body: `DeletePolicyRequest` with `category` and `priority`
  - notes: the `authorization` metadata carries `Bearer <token>` for an admin
- response:
  - body: `DeletePolicyResponse`, an empty message, rendered as `{}`
- status: NOT_FOUND when the pair has no stored policy, as `access`/`low` has once the claim above deleted it
- verify: grpc_status(code="NOT_FOUND")
- arrange: body(field="category", value="access")
- arrange: body(field="priority", value="low")
- arrange: header(name="authorization", value="Bearer $ADMIN_TOKEN")
- auth: PERMISSION_DENIED when the caller is an agent, because the service checks the role before it looks the pair up
- verify: grpc_status(code="PERMISSION_DENIED")
- arrange: body(field="category", value="access")
- arrange: body(field="priority", value="low")
- arrange: header(name="authorization", value="Bearer $AGENT_TOKEN")
- code: `repo://zeta/sla/server/server.go::DeletePolicy` @1e64cdd522a8
- code: `repo://zeta/sla/service/service.go::DeletePolicy` @650d6c0ab401
- code: `repo://zeta/sla/store/store.go::DeletePolicy` @f0fdf89875ed
- contract: `repo://zeta/proto/sla/v1/sla.proto`
- detail: [SLA policy](../concepts/sla-policy.md)
