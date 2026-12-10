---
type: runbook
slug: sla-local
title: SLA stack (local compose)
---
# SLA stack (local compose)

This runbook brings up the [SLA service](../grpc/sla-service.md) the way the repository's own
compose file does, with every service it calls and every process that feeds its timers. The
stack listens on the host, so the SLA server answers on port 50055 and the OIDC mock that
signs callers' tokens answers on port 9000.

The `sla-api` container serves the gRPC API. It calls `user-api` to learn the caller's role
and `ticket-api` to read a ticket a customer asks about. The `sla-clock` container starts and
moves the timers from the ticket change events that `dynamostream-tickets` publishes, and it
scans the running timers once a minute. The `sla-escalate` container raises the priority of a
breached ticket. Floci emulates DynamoDB, EventBridge and SQS, and the `setup` job creates the
tables, the bus, the rules and the queues before any service starts. The seed step loads the
sample users, teams, tickets, policies and timers, and it skips what already exists.

Each caller credential is an OIDC token the mock signs for one seeded account. The run mints
them after bring-up, and a token lives fifteen minutes.

- driver: grpc
- environment: [local](local.md)
- surfaces: [SLA service](../grpc/sla-service.md)
- entry-url: grpc://localhost:50055
- boot-timeout: 1800
- working-directory: repo://zeta
- secrets:
  - ADMIN_TOKEN: curl -sf http://localhost:9000/tokens/admin
  - AGENT_TOKEN: curl -sf http://localhost:9000/tokens/alex
  - CUSTOMER_TOKEN: curl -sf http://localhost:9000/tokens/casey
  - OTHER_CUSTOMER_TOKEN: curl -sf http://localhost:9000/tokens/dana

## Steps

### stack

- kind: service
- run: docker compose up -d --build --wait oidc-mock user-api ticket-api dynamostream-tickets sla-api sla-clock sla-escalate && docker compose run --rm setup seed
- timeout: 1800
