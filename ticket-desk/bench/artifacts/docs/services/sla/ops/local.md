---
type: environment
slug: local
title: Local compose stack
---
# Local compose stack

The local environment is the repository's compose project `zeta` on one machine. The
[runbook](sla-local.md) brings it up. Floci stands in for DynamoDB, EventBridge and SQS, and an
OIDC mock signs the callers' tokens.

- selector: the default when no environment is named
- services:
  - sla-api: grpc://localhost:50055
  - ticket-api: grpc://localhost:50051
  - user-api: grpc://localhost:50052
  - oidc-mock: http://localhost:9000
- backing:
  - floci: http://localhost:4566, in-memory DynamoDB tables `sla_timers` and `sla_policies`, the `ticket-desk` bus and the `zeta-sla` and `zeta-sla-escalate` queues
- local-only: true
- code: `repo://zeta/docker-compose.yml` @f37e4a74b16e
