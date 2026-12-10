---
type: fixture
slug: sla-access-low-policy
title: access/low policy
---
# access/low policy

This fixture stores an [SLA policy](../concepts/sla-policy.md) for the `access`/`low` pair, which
the seed leaves without one. It stores 480 and 2400 minutes with both flags set, the same targets
and flags `access`/`low` tickets get from the `other`/`low` fallback, so the policy changes no
ticket's timers. It signs in as the seeded admin through the OIDC mock and calls
[UpsertPolicy](../grpc/upsert-policy.md), then reads the pair back with
[GetPolicy](../grpc/get-policy.md).

- lifetime: scenario

## Steps

### store-policy

- kind: seed
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/admin)" -d '{"policy":{"category":"access","priority":"low","first_response_minutes":480,"resolution_minutes":2400,"notify_team_lead":true,"raise_priority":true}}' localhost:50055 sla.v1.SlaService/UpsertPolicy

### policy-stored

- kind: verify
- run: grpcurl -plaintext -H "authorization: Bearer $(curl -sf http://localhost:9000/tokens/admin)" -d '{"category":"access","priority":"low"}' localhost:50055 sla.v1.SlaService/GetPolicy
