# gamma

The web frontends for the IT support desk. Two SvelteKit apps share one yarn workspace.

| App | Port | For |
| --- | --- | --- |
| `apps/customer-ui` | 5173 | Customers open tickets, follow them, reply, search help articles, see their devices and inbox. |
| `apps/it-portal` | 5174 | Agents work the queue, tickets, devices and knowledge base. Admins manage roles, teams, SLA policies, scheduled reports and the audit log. |

The browser talks only to the SvelteKit server of its app. That server signs the user in with OpenID Connect and calls the zeta backend over gRPC. No page or script in the browser reaches a backend port.

## Layout

```
apps/customer-ui/    SvelteKit app, adapter-node
apps/it-portal/      SvelteKit app, adapter-node
packages/common/     session and sign-in, gRPC clients, the handle hook, shared components
packages/protobuf/   clients generated from zeta/proto, committed
charts/web/          one Helm chart for both apps
tf/                  Terraform: namespace and one helm_release per app
Dockerfile           multi-stage, ARG APP picks the app
```

Data goes through `+page.server.ts` loads and form actions. `+server.ts` files exist only for the attachment upload proxy and the notifications event stream.

## Requirements

- Node 24 and yarn 4 (`corepack enable`)
- `buf` to regenerate the clients
- The zeta stack for anything that needs data (see the zeta README)
- Helm and Terraform to work on the deployment

## Run locally

Start the zeta stack first, then:

```
cp .env.example .env
make install
make dev
```

`make dev` serves customer-ui on http://localhost:5173 and it-portal on http://localhost:5174. Sign in with one of the six accounts of the local identity provider: `casey@example.com` and `dana@example.com` (customers), `alex@example.com`, `blair@example.com` and `morgan@example.com` (agents), `admin@example.com`.

If the identity provider advertises a hostname the browser or this machine cannot resolve, set `OIDC_INTERNAL_URL` (where the server calls the provider) and `OIDC_PUBLIC_URL` (where the browser is sent). Leave both empty otherwise.

## Environment

The apps read the root `.env` in development. In production the chart supplies the same keys.

| Variable | Meaning |
| --- | --- |
| `OIDC_ISSUER` | Issuer URL of the identity provider. |
| `OIDC_INTERNAL_URL`, `OIDC_PUBLIC_URL` | Optional addresses for a provider whose issuer is not reachable as written. |
| `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` | The registered client. The secret may be empty for a public client. |
| `SESSION_SECRET` | Signs the session cookies. Required. |
| `PUBLIC_APP_URL` | The address of the app as the browser sees it. It builds the sign-in redirect. |
| `BODY_SIZE_LIMIT` | Largest request body the Node server accepts. Uploads need `15M`. |
| `GRPC_<SERVICE>_ADDR` | Address of a domain service: `TICKET`, `USER`, `NOTIFICATIONS`, `ASSET`, `SLA`, `KNOWLEDGE`, `ATTACHMENT`, `AUDIT`, `REPORTING`. Defaults to `localhost:5005x`. |

## Sign-in

1. A request without a session is redirected to `/auth/login`, which starts an authorization code flow with PKCE.
2. `/auth/callback` exchanges the code, loads the profile and role from the user service, and stores the tokens in a server-side session.
3. The browser holds only an HttpOnly cookie named after the app. Tokens never reach the page.
4. The server refreshes the access token shortly before it expires. A failed refresh ends the session.
5. `POST /auth/logout` drops the session.

The portal lets agents and admins in and sends everyone else away. `/admin` needs the admin role.

## Commands

| Command | Does |
| --- | --- |
| `make install` | Install dependencies. |
| `make gen` | Regenerate `packages/protobuf` from `../../../zeta/proto`. |
| `make dev` | Run both apps with hot reload. |
| `make build` | Build both apps into `apps/*/build`. |
| `make test` | Run the Vitest suites. |
| `make check` | Run svelte-check on all three projects. |

To serve a build, export the environment and run `node build` inside the app folder.

## Tests

Vitest covers the gRPC client factory, session refresh, the handle hook, shared components and each app's load functions and form actions with the gRPC clients stubbed. There are no browser tests.

## Deploying

1. Build and push one image per app: `docker build --build-arg APP=customer-ui -t example.com/gamma/customer-ui:<tag> .`
2. Set the variables in `tf/env/<env>.tfvars`. Pass `oidc_client_secret` and `session_secret` on the command line or from the environment, never in a file.
3. Apply: `terraform -chdir=tf init` then `terraform -chdir=tf apply -var-file=env/dev.tfvars`.

The chart `charts/web` renders a ConfigMap from `values.config`, a Secret from `values.secrets` (or reads `existingSecret`), a Deployment running `node build`, a Service and an Ingress. The service addresses under `config.grpc` point at the zeta services in the cluster.
