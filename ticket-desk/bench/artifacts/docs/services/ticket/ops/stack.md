---
type: runbook
slug: stack
title: Ticket stack (local compose)
---
# Ticket stack (local compose)

The ticket server runs from the repository's compose file with the services it calls: the user service answers who the caller is and who a person is, the asset service answers whether a device exists, the OIDC mock signs the callers' tokens, and Floci stands in for DynamoDB. The `setup` job creates the tables before any server starts, and `zeta seed` then loads six accounts, two teams and fourteen tickets, `TD-1` to `TD-14`.

The seeded accounts are `casey` and `dana` (customers), `alex` and `morgan` (agents of team `workplace`), `blair` (agent of team `network`) and `admin`. The OIDC mock hands out a fifteen-minute token for any of them at `GET /tokens/<login>`. Calls between services carry the shared service token, whose caller has the `system` role.

- driver: grpc
- surfaces: [ticket](../grpc/ticket.md)
- entry-url: grpc://localhost:50051
- working-directory: repo://zeta
- boot-timeout: 1800
- secrets:
  - CASEY_TOKEN: curl -sf localhost:9000/tokens/casey
  - DANA_TOKEN: curl -sf localhost:9000/tokens/dana
  - ALEX_TOKEN: curl -sf localhost:9000/tokens/alex
  - SERVICE_TOKEN: docker exec zeta-ticket-api-1 printenv SERVICE_TOKEN

## Steps

### start

- kind: service
- run: docker compose up -d --build --wait ticket-api user-api asset-api oidc-mock && docker compose run --rm setup seed
