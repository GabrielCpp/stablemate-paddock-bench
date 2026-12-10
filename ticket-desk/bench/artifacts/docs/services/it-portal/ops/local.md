---
type: runbook
slug: local
title: it-portal on this machine
---
# it-portal on this machine

The stack a run brings up from a clean checkout: a private copy of the backend, the seed that
fills it, and the portal built once and served by its Node adapter on port 5374. Port 5374 keeps clear of
5174, the port the app's own `dev` script takes, so a portal somebody started by hand is never
mistaken for this one.

The portal is useless without the backend: every page signs the user in through the backend's
identity provider and loads its data from the backend's gRPC services. The backend is the
`zeta` workspace member, checked out beside this repository, and it runs only as its own compose
stack: an AWS emulator, the identity provider, the domain services and their workers. This
runbook starts that stack as its own compose project, `it-portal-book`, with
[an override](zeta-override.yml) that publishes each port the portal needs on a free one and
publishes nothing else, so it never collides with another copy on this machine:

| Service | Address |
| --- | --- |
| identity provider | `http://127.0.0.1:29000`, issuer `http://oidc-mock:9000` |
| file store, for upload and download links | `http://localhost:24566` |
| ticket, user, notifications, asset, SLA, knowledge, attachment, audit, reporting | `127.0.0.1:52051` to `127.0.0.1:52059`, in that order |

The seed then fills the backend with the six local accounts and their teams, tickets, devices
and articles. The portal's client is `ticket-desk-web` with the secret `local-web-secret`. The
issuer stays the provider's name inside the compose network, because the provider signs its
tokens with that name. `OIDC_INTERNAL_URL` is where the portal's server fetches the provider's
discovery document and keys, and `OIDC_PUBLIC_URL` is where it sends the browser to sign in.

The portal answers `GET /healthz` with the body `ok` before it reads any session, so the health
check proves the SvelteKit server is up and nothing more. Signing in and loading a page prove
the backend, in the [signed-in agent](../fixtures/portal-agent.md) fixture and the
[queue](../gui/screens/queue.md).

- driver: web
- environment: [it-portal local](environment-local.md)
- surfaces: [Queue](../gui/screens/queue.md)
- code: `repo://gamma/apps/it-portal/src/hooks.server.ts` @f98e7663abc1
- entry-url: http://localhost:5374
- health-path: /healthz
- identity: ok
- reuse: never
- boot-timeout: 2400
- stop: docker compose -p it-portal-book -f ../zeta/docker-compose.yml -f docs/services/it-portal/ops/zeta-override.yml down -v --remove-orphans

## Steps

### node

Fetches the newest Node 24 release into a cache folder outside the checkout, once.

- kind: prepare
- run: d="$HOME/.cache/it-portal-book/node"; if [ ! -x "$d/bin/node" ]; then f=$(curl -fsSL https://nodejs.org/dist/latest-v24.x/SHASUMS256.txt | grep -o 'node-v24[0-9.]*-linux-x64.tar.gz' | head -n1); mkdir -p "$d"; curl -fsSL "https://nodejs.org/dist/latest-v24.x/$f" | tar -xz -C "$d" --strip-components=1; fi; "$d/bin/node" --version
- working-directory: repo://gamma
- timeout: 600

### free-ports

Removes what an earlier run of this project left, then proves no other process holds a port
this stack publishes.

- kind: prepare
- run: docker compose -p it-portal-book -f ../zeta/docker-compose.yml -f docs/services/it-portal/ops/zeta-override.yml down -v --remove-orphans && ! ss -ltnH | awk '{print $4}' | grep -E ':(5374|29000|24566|5205[1-9])$'
- timeout: 120

### backend

Builds and starts the backend stack, and waits until every service reports healthy.

- kind: prepare
- run: docker compose -p it-portal-book -f ../zeta/docker-compose.yml -f docs/services/it-portal/ops/zeta-override.yml up -d --build --wait
- timeout: 1500

### file-store

Waits until the AWS emulator answers on its published port.

- kind: prepare
- run: curl -sS -o /dev/null --retry 10 --retry-connrefused http://localhost:24566/
- timeout: 120

### seed

Loads the six local accounts and their data into the backend.

- kind: prepare
- run: docker compose -p it-portal-book -f ../zeta/docker-compose.yml -f docs/services/it-portal/ops/zeta-override.yml run --rm setup seed
- timeout: 300

### install

Enables yarn 4 through corepack and installs the workspace from its lockfile.

- kind: prepare
- run: export PATH="$HOME/.cache/it-portal-book/node/bin:$PATH" COREPACK_ENABLE_DOWNLOAD_PROMPT=0; corepack enable --install-directory "$HOME/.cache/it-portal-book/node/bin" && yarn install --immutable
- working-directory: repo://gamma
- timeout: 1200

### build

Builds the portal once with its Node adapter into `apps/it-portal/build`, so every page is
compiled before the first scenario opens one.

- kind: prepare
- run: export PATH="$HOME/.cache/it-portal-book/node/bin:$PATH"; cd apps/it-portal && node ../../node_modules/vite/bin/vite.js build
- working-directory: repo://gamma
- timeout: 600

### serve

Serves the built portal on port 5374. `PUBLIC_APP_URL` builds the sign-in redirect and
`ORIGIN` is the address form posts must come from, so both name the same port. Each `GRPC_*`
address points the portal at this stack's copy of that service.

- kind: service
- run: export PATH="$HOME/.cache/it-portal-book/node/bin:$PATH" HOST=127.0.0.1 PORT=5374 ORIGIN=http://localhost:5374 PUBLIC_APP_URL=http://localhost:5374 SESSION_SECRET=it-portal-book-session-secret-0123456789 OIDC_ISSUER=http://oidc-mock:9000 OIDC_INTERNAL_URL=http://127.0.0.1:29000 OIDC_PUBLIC_URL=http://127.0.0.1:29000 OIDC_CLIENT_ID=ticket-desk-web OIDC_CLIENT_SECRET=local-web-secret BODY_SIZE_LIMIT=15M GRPC_TICKET_ADDR=127.0.0.1:52051 GRPC_USER_ADDR=127.0.0.1:52052 GRPC_NOTIFICATIONS_ADDR=127.0.0.1:52053 GRPC_ASSET_ADDR=127.0.0.1:52054 GRPC_SLA_ADDR=127.0.0.1:52055 GRPC_KNOWLEDGE_ADDR=127.0.0.1:52056 GRPC_ATTACHMENT_ADDR=127.0.0.1:52057 GRPC_AUDIT_ADDR=127.0.0.1:52058 GRPC_REPORTING_ADDR=127.0.0.1:52059; cd apps/it-portal && exec node build
- working-directory: repo://gamma
- timeout: 300
- health: curl -fsS http://localhost:5374/healthz | grep -qx ok
