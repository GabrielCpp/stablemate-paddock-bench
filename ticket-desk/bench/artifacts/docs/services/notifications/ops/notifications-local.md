---
type: runbook
slug: notifications-local
title: Notifications stack (local)
---
# Notifications stack (local)

The runbook brings up the notifications gRPC server on `localhost:50053` from the repository's
own compose file, with every service it calls. The server answers callers. A second process from
the same image, `handle dispatch`, consumes the `zeta-notifications` queue and writes the
notifications a caller then reads. The user service answers the dispatcher's directory and
preference lookups, the OIDC mock signs the callers' tokens, and floci emulates DynamoDB,
EventBridge and SQS. The messaging and push stubs stand in for the SMS and push providers.

The stack seeds the shared sample data set before the server starts. Its six accounts are the
ones the OIDC mock signs tokens for: `casey` and `dana` (customers), `alex`, `blair` and `morgan`
(agents) and `admin` (admin). The seed registers one android device for `casey`, push token
`device-token-casey-1`.

Each secret below is minted once the server answers. A user token comes from the OIDC mock's
`GET /tokens/<login>` route and lives 15 minutes. The service token is the one the compose file
hands every backend, read back out of the running server container.

- driver: grpc
- environment: [Notifications local stack](environment-local.md)
- surfaces: [Notifications service](../grpc/notifications-service.md)
- code: `repo://zeta/notifications/app/commands.go::NewRootCmd` @8d935fb3d871
- code: `repo://zeta/notifications/app/container.go::ServeRunner` @c3cf3b8ee220
- entry-url: grpc://localhost:50053
- reuse: if-fresh
- fresh: false
- boot-timeout: 2400
- working-directory: repo://zeta
- secrets:
  - SERVICE_TOKEN: docker inspect --format '{{range .Config.Env}}{{if eq (index (split . "=") 0) "SERVICE_TOKEN"}}{{index (split . "=") 1}}{{end}}{{end}}' zeta-notifications-api-1
  - ADMIN_TOKEN: curl -fsS --retry 30 --retry-all-errors --retry-delay 1 http://localhost:9000/tokens/admin
  - CASEY_TOKEN: curl -fsS --retry 30 --retry-all-errors --retry-delay 1 http://localhost:9000/tokens/casey
  - DANA_TOKEN: curl -fsS --retry 30 --retry-all-errors --retry-delay 1 http://localhost:9000/tokens/dana
  - ALEX_TOKEN: curl -fsS --retry 30 --retry-all-errors --retry-delay 1 http://localhost:9000/tokens/alex
  - BLAIR_TOKEN: curl -fsS --retry 30 --retry-all-errors --retry-delay 1 http://localhost:9000/tokens/blair
  - MORGAN_TOKEN: curl -fsS --retry 30 --retry-all-errors --retry-delay 1 http://localhost:9000/tokens/morgan

## Steps

### build

The step builds every image the stack runs from the checkout.

- kind: prepare
- run: docker compose build floci setup oidc-mock messaging-stub push-stub user-api notifications-api notifications-dispatch
- timeout: 2400

### setup

The step starts floci and creates the tables, event bus, queues and rules the services expect.

- kind: prepare
- run: docker compose run --rm setup
- timeout: 600

### seed

The step loads the sample data set into every service, the notifications device included.

- kind: prepare
- run: docker compose run --rm setup seed
- timeout: 600
- code: `repo://zeta/notifications/app/seed.go::Seed` @88c33a1364a2

### serve

The step runs the server, the dispatcher and what they call in the foreground.

- kind: service
- run: docker compose up --no-build oidc-mock messaging-stub push-stub user-api notifications-api notifications-dispatch
- timeout: 900
- health: curl -fsS http://localhost:9000/healthz && docker compose ps --status running --services | grep -qx notifications-dispatch && docker compose ps --status running --services | grep -qx user-api
