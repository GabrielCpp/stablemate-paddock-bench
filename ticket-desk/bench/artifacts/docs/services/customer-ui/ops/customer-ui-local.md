---
type: runbook
slug: customer-ui-local
title: customer-ui-local
---
# customer-ui-local

Brings the customer app up from a clean checkout on `http://127.0.0.1:15173`, beside a private
copy of the backend. The app is useless without the backend: every page signs the customer in
through the backend's identity provider and loads its data from the backend's gRPC services.

The backend is the `zeta` workspace member, checked out beside this repository, and it runs
only as its own compose stack: an AWS emulator, the identity provider, the domain services and
their workers. This runbook starts that stack as its own compose project, `customer-ui-book`,
with [an override](zeta-override.yml) that publishes each port the app needs on a free one and
publishes nothing else, so it never collides with another copy on this machine:

| Service | Address |
| --- | --- |
| identity provider | `http://127.0.0.1:19000`, issuer `http://oidc-mock:9000` |
| file store, for upload and download links | `http://localhost:14566` |
| ticket, user, notifications, asset, SLA, knowledge, attachment, audit, reporting | `127.0.0.1:51051` to `127.0.0.1:51059`, in that order |

The seed then fills the backend with the six local accounts and their tickets, devices and
articles. The app itself is built with a Node it fetches, and served from the build with the
environment its README lists. `ORIGIN` is set because a built app otherwise takes every request
for `https`, and refuses each form post as cross-site. `/healthz` is the app's readiness route
and answers `ok` without sign-in.

- driver: web
- environment: [Local](environment-local.md)
- surfaces: [Home](../gui/screens/home.md)
- entry-url: http://127.0.0.1:15173
- health-path: /healthz
- identity: ok
- reuse: never
- boot-timeout: 2400
- stop: docker compose -p customer-ui-book -f ../zeta/docker-compose.yml -f docs/services/customer-ui/ops/zeta-override.yml down -v --remove-orphans
- detail: [The customer desk](../concepts/customer-desk.md)

## Steps

### node

- kind: prepare
- run: mkdir -p "$HOME/.cache/customer-ui-book" && cd "$HOME/.cache/customer-ui-book" && { [ -x node-v24.6.0-linux-x64/bin/node ] || curl -fsSL https://nodejs.org/dist/v24.6.0/node-v24.6.0-linux-x64.tar.xz | tar -xJ; } && node-v24.6.0-linux-x64/bin/node --version
- timeout: 300

### free-ports

- kind: prepare
- run: docker compose -p customer-ui-book -f ../zeta/docker-compose.yml -f docs/services/customer-ui/ops/zeta-override.yml down -v --remove-orphans && ! ss -ltnH | awk '{print $4}' | grep -E ':(15173|19000|14566|5105[1-9])$'
- timeout: 120

### backend

- kind: prepare
- run: docker compose -p customer-ui-book -f ../zeta/docker-compose.yml -f docs/services/customer-ui/ops/zeta-override.yml up -d --build --wait
- timeout: 1500

### file-store

- kind: prepare
- run: curl -sS -o /dev/null --retry 10 --retry-connrefused http://localhost:14566/
- timeout: 120

### seed

- kind: prepare
- run: docker compose -p customer-ui-book -f ../zeta/docker-compose.yml -f docs/services/customer-ui/ops/zeta-override.yml run --rm setup seed
- timeout: 300

### build

- kind: prepare
- run: export PATH="$HOME/.cache/customer-ui-book/node-v24.6.0-linux-x64/bin:$PATH" COREPACK_ENABLE_DOWNLOAD_PROMPT=0 && corepack yarn install --immutable && corepack yarn workspace @gamma/customer-ui build
- working-directory: repo://gamma/
- timeout: 900

### serve

- kind: service
- run: export PATH="$HOME/.cache/customer-ui-book/node-v24.6.0-linux-x64/bin:$PATH" HOST=127.0.0.1 PORT=15173 ORIGIN=http://127.0.0.1:15173 PUBLIC_APP_URL=http://127.0.0.1:15173 SESSION_SECRET=customer-ui-book-session-secret-0001 OIDC_ISSUER=http://oidc-mock:9000 OIDC_INTERNAL_URL=http://127.0.0.1:19000 OIDC_PUBLIC_URL=http://127.0.0.1:19000 OIDC_CLIENT_ID=ticket-desk-web OIDC_CLIENT_SECRET=local-web-secret BODY_SIZE_LIMIT=15M GRPC_TICKET_ADDR=127.0.0.1:51051 GRPC_USER_ADDR=127.0.0.1:51052 GRPC_NOTIFICATIONS_ADDR=127.0.0.1:51053 GRPC_ASSET_ADDR=127.0.0.1:51054 GRPC_SLA_ADDR=127.0.0.1:51055 GRPC_KNOWLEDGE_ADDR=127.0.0.1:51056 GRPC_ATTACHMENT_ADDR=127.0.0.1:51057 GRPC_AUDIT_ADDR=127.0.0.1:51058 GRPC_REPORTING_ADDR=127.0.0.1:51059 && exec node apps/customer-ui/build
- working-directory: repo://gamma/
- health: curl -fsS http://127.0.0.1:15173/healthz | grep -qx ok
