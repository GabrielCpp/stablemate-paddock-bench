---
type: environment
slug: environment-local
title: Notifications local stack
---
# Notifications local stack

The local stack is the repository's compose project `zeta`, run on this machine. Its ports are
fixed by the compose file, so one copy runs at a time.

- selector: the stack a notifications run brings up when no environment is named
- services:
  - notifications-api: grpc://localhost:50053
  - user-api: grpc://localhost:50052
  - oidc-mock: http://localhost:9000
  - messaging-stub: http://localhost:9100
  - push-stub: http://localhost:9200
- backing:
  - floci: http://localhost:4566, in-memory DynamoDB, EventBridge and SQS
- local-only: true
- sharing: shared
