---
type: environment
slug: local
title: Local
---
# Local

The gateway and every service it calls, run as plain processes on this machine from a clean
checkout of `zeta`. Each port sits in the 47000 range, away from the ports the desk's compose file
publishes, so another book's stack can run beside this one. Everything the stack keeps lives in
memory and is gone when it stops. The [local stack runbook](local-stack.md) brings it up.

- selector: the default, and the only environment of this book
- local-only: true
- services:
  - mobile-gateway REST: http://127.0.0.1:47080, gRPC side 127.0.0.1:47060
  - ticket: 127.0.0.1:47051
  - user: 127.0.0.1:47052
  - notifications: 127.0.0.1:47053
  - asset: 127.0.0.1:47054
  - sla: 127.0.0.1:47055
  - knowledge: 127.0.0.1:47056
  - attachment: 127.0.0.1:47057
  - identity provider (the desk's OIDC mock): http://127.0.0.1:47900
- backing:
  - AWS emulator (moto) for DynamoDB, S3, EventBridge and SQS: http://127.0.0.1:47566
  - state, logs and tools: `$HOME/.cache/zeta-mobile-gateway-book`
