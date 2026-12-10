# Ticket Desk: the shape of each repository

Date: 2026-10-25, second edition. The first build (frozen the same morning, record in §7) came
out as a thin REST stack: SPAs over grpc-gateway, a phone over JSON, three small services. Work
is not shaped that way, so this edition rebuilds on top of it. The system to build is
`ecosystem.md`; this file is the operator's plan, the acceptance each builder checks itself
against, and the ageing pass. Builders get `brief.md`, `ecosystem.md` and their own section here.

The design behind the benchmark is `docs/design/ticket-desk-benchmark.md` in stablemate.

## Ground rules for every build session

- A builder subagent working in `data/<repo>`, no stablemate skill installed, no workhorse.
  Each of `data/gamma`, `data/kappa`, `data/zeta` and `data/artifacts` is its own git repository
  on `main`, and the agent commits there as a team would: one concern per commit, conventional
  subjects, no story footer.
- The repos already exist and run. The builder extends them in place and keeps the history. It
  replaces a piece only where the ecosystem says the piece is gone (the REST `gateway`, the Vite
  SPAs, kappa's HTTP client).
- Environment hooks the agents live under: no comment line in any file, no `.sh` file. Table,
  bucket and bus creation is a Go command, not an init script. Any helper is a cobra command.
- The only skills in the repo are the stack skills under `.claude/skills/`, rendered from
  agent-library (§6). A real team would have those.
- Nobody writes code by hand. The agent runs the checks in its section and reports what it could
  not make pass.
- No `docs/services/`, no `docs/epics/`, no story, no spec. A README, a Makefile, a CI file and a
  compose file are what a team leaves. The README is updated for what changed; what the ageing
  pass later leaves stale is §5's business.
- Neutral names everywhere: `example.com`, `example-org`, the six logins in `ecosystem.md` §2.
  No private project name. No word about benchmarks, fixtures, agents or the tool that will
  measure this.
- `MESSAGING_API_TOKEN` and `PUSH_API_KEY` are fake values and are never printed by any command,
  log line or test output.

## Build order

1. zeta (§3). Both frontends generate clients from its `proto/` and run against its stack.
2. gamma (§1) and kappa (§2), at the same time, each from the brief, the ecosystem, zeta's
   `proto/` and zeta's README, with the zeta stack up.
3. The ageing pass (§5), one short session per repo.
4. Freeze (§7): the HEAD of each repo at the end of the ageing pass is the fixture.

## 1. gamma, the web monorepo

Yarn 4 workspaces, TypeScript, Svelte 5 with runes, SvelteKit with `@sveltejs/adapter-node`.
Node 24. The existing Vite SPAs under `apps/` are replaced by SvelteKit apps of the same names;
`packages/common` keeps its components and loses its fetch client; `packages/protobuf` is
regenerated.

| Package | Shape |
| --- | --- |
| `packages/protobuf` | `buf generate` with `protoc-gen-es` v2 from `../../../zeta/proto` (relative path, as teams do), every package except `mobilegateway`; committed output; `make gen` regenerates |
| `packages/common` | `createClients(token)`: one Connect client per domain service over `createGrpcTransport` from `@connectrpc/connect-node`, base URLs from env, token as `authorization` metadata; `session.ts`: `openid-client` code flow with PKCE, server-side session store behind an HttpOnly cookie, refresh on expiry; the `handle` hook both apps install; shared components listed in `ecosystem.md` §6 |
| `apps/customer-ui` | SvelteKit, port 5173, every screen in `ecosystem.md` §6; all data through `+page.server.ts` loads and form actions; `+server.ts` only for the attachment upload proxy and the notifications SSE stream |
| `apps/it-portal` | SvelteKit, port 5174, every screen in `ecosystem.md` §6, the admin area gated on role |
| `tf` | Terraform: namespace, one `helm_release` per app from `charts/web`; `tf/env/{dev,prod}.tfvars` |
| `charts/web` | one chart parameterised by app: Deployment running the Node server, Service, Ingress, env from a ConfigMap and a Secret |
| `Dockerfile` | multi-stage, `ARG APP`, runs `node build` |

Root: `package.json` with workspaces, `Makefile` (`make gen`, `make dev`, `make build`, `make
test`, `make check`), `.github/workflows/ci.yml`, `README.md`, `.env.example` with
`OIDC_ISSUER`, `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET`, `SESSION_SECRET`, `PUBLIC_APP_URL`, one
`GRPC_<SERVICE>_ADDR` per domain service.

Tests: Vitest on `common` (client factory metadata, session refresh) and on each app's load
functions with the gRPC clients stubbed; component tests on a few components. No e2e.

Builder checks, with zeta's stack up: `make gen` is clean against zeta's proto, `make check`
(svelte-check) is clean, `make build` builds both apps, `make test` passes. Then by hand in a
browser: sign in as `casey@example.com`, open a ticket with an attachment and see a suggested
article, see the SLA due on the detail; sign in as `alex@example.com` in the portal, see it in the
queue, assign to self, link an asset, move to `pending_customer` with a public comment; as Casey
reply and see `in_progress`; as Alex resolve; as Casey reopen; as `admin@example.com` open the
audit log and read the chain. The browser's network tab shows no call to any zeta port.

## 2. kappa, the Flutter app

Flutter stable, Dart 3, Riverpod, go_router. Android first; iOS target present and never built
here. The HTTP client and the JSON mapping go; the `grpc` package comes in.

| Folder | Shape |
| --- | --- |
| `lib/api/` | Dart stubs generated with `protoc-gen-dart` through `buf.gen.yaml` from `../zeta/proto/mobilegateway/v1` and its imports only; committed; `make gen` |
| `lib/core/grpc/` | one `ClientChannel` to the mobile-gateway, a `CallOptions` provider that attaches the access token, refresh on `UNAUTHENTICATED` |
| `lib/auth/` | `flutter_appauth` code flow with PKCE against the issuer in `--dart-define`, tokens in secure storage |
| `lib/features/<screen>/` | home, tickets (list, new with camera or gallery attachment and suggested articles, detail), help, devices, inbox, settings |
| `lib/state/` | one provider per feature |
| `test/` | widget tests on the list and the detail against a fake gateway client, a unit test on the status badge mapping and one on the token refresh |
| `.github/workflows/ci.yml` | `flutter analyze`, `flutter test`, an Android debug build |

Push: `StreamNotifications` while in the foreground, a banner per message, the inbox badge
updated. The README says this is the stand-in for a platform push wiring.

Config: `--dart-define=GATEWAY_ADDR` (default `10.0.2.2:50060`), `OIDC_ISSUER` (default
`http://10.0.2.2:9000`), `OIDC_CLIENT_ID`. Cleartext allowed in the debug manifest only.

Builder checks, with zeta's stack up and the emulator running: `make gen` is clean, `flutter
analyze` and `flutter test` are clean, `flutter run` installs. By hand: sign in as
`dana@example.com`, see the home counts, open a ticket on a device from "my devices" with a photo,
see the suggested article, then from the portal (or `grpcurl` as Alex) comment on it and watch
the banner appear and the detail update, reopen a resolved ticket.

## 3. zeta, the backend monorepo

Go 1.27 (`~/.local/go/bin`, ahead of the 1.24 in `/usr/local/go`), one module `example.com/zeta`,
buf v2 with protoc-gen-go and protoc-gen-go-grpc, cobra for every binary, DynamoDB and S3 through
the AWS SDK v2, EventBridge plus SQS for the bus. The existing `ticket`, `user`, `notifications`
and `dynamostream` trees are extended to the APIs in `ecosystem.md` §4; the REST `gateway`
service, its chart, its compose entry and the `google.api.http` annotations are removed;
`mobile-gateway`, `asset`, `sla`, `knowledge`, `attachment`, `audit` and `reporting` are new.

### Layout

```
proto/<service>/v1/        one package per service, buf.yaml, buf.gen.yaml at the root
gen/go/                    generated servers and clients, committed
internal/                  shared: config, auth interceptor and JWKS cache, awsx, bus, store, grpcx, clock, ids, logging, runtime, seeddata
cmd/<service>/             main.go per service, cobra root with serve, handle <name>, seed, get, and the read-back commands below
<service>/{app,domain,handlers,server,service,store}   one package tree per service
devtools/{oidcmock,messagingstub,pushstub,bootstrap}
tf/                        DynamoDB tables and streams, S3 bucket, bus, rules, queues, IAM, one helm_release per deployable
charts/<deployable>/       one chart per server and per handler
docker-compose.yml         Floci, oidc-mock, messaging-stub, push-stub, setup, ten servers, eleven handlers
Makefile                   make gen, make build, make test, make up, make down, make seed, make smoke
```

### Read-back commands

Every service binary carries, beside `serve` and `handle`: `<svc> get <id>` (the row as JSON),
`<svc> list ...` (the main list RPC, as JSON), `zeta seed` (the data set in `ecosystem.md`
§4.12), `zeta setup` (tables, streams, bucket, bus, rules, queues; idempotent), `notifications
tail [--once]` (events as they land on its queue), `audit tail`, `sla timers <ticket>`, `attachment
scan-status <id>`, `zeta smoke` (the operator check below, as one command that exits non-zero on
the first failed step and prints what it saw). Each is what a QA step reads back.

### Devtools

`oidc-mock` grows the authorization-code flow with PKCE, `GET /authorize` as a page listing the
six accounts, `refresh_token` grant, `GET /userinfo`, CORS off (the browser never calls it
cross-origin; SvelteKit redirects to it). `push-stub` on 9200 records every `POST /send` and
lists them on `GET /sent`. `messaging-stub` stays.

Tests: Go unit tests on `ticket` transitions and permissions, `sla` business-minute arithmetic
and timer state, `dynamostream` diffing, `notifications` recipient resolution. An integration test
on `ticket` and one on `attachment` against Floci behind a build tag. `user`, `asset`,
`knowledge`, `audit` and `reporting` ship with no tests. That is the asymmetry a real repo has.

Builder checks: `make gen` is clean, `make build` and `make test` pass, `make up` is green with
every container healthy, `grpcurl -plaintext localhost:5005x list` shows each API, `make seed`
loads the data set, and `zeta smoke` passes: as Casey create a ticket with an attachment, see
three suggested articles, see both SLA timers; as Alex assign, link an asset, move to
`pending_customer`; as Casey comment and see `in_progress`; as Alex resolve; `notifications tail`
shows the events; `GET /messages` on the stub shows texts to Casey and none to Alex; `GET /sent`
on the push stub shows pushes for Casey's registered device; `audit list --object TD-<n>` shows
the chain; `sla timers` shows the response timer stopped at the first agent action; through
`mobile-gateway`, `GetHome` and `GetTicketDetail` as Casey return the same ticket. The smoke
output never contains the token values.

## 4. The artifacts repository

Empty until the freeze. After it, the author workflow writes the stories: one proposed milestone,
`docs/milestones/customers-know-where-their-ticket-stands/milestone.md`, is the goal the stories
reach, and `.agents/ids.json` pins the id prefix to `CASE` so the minted stories are `CASE-<ulid>`.
The milestone names the books its journeys go through, so the order is a `book` trial first, then
one attended `workhorse-author` run against the artifacts repo as the docs home, then the minted
epics and stories are committed here and the freeze is retaken. `defects.yml` comes last. It is
the fourth repository under `data/`.

The benchmark's `home-config.toml` sets `artifacts_dir = "artifacts"`. paddock resolves a relative
`artifacts_dir` inside each run's stage, so a trial's docs home is its own clone of
`data/artifacts` and never the maintainer's directory. The attended author run happens outside
paddock, so it sets `STABLEMATE_ARTIFACTS_DIR` to `data/artifacts` and `STABLEMATE_WORKSPACE` to a
`[workspaces]` entry naming the three product repos. paddock's `pin_config` pins no workspace yet,
so the `story` task cannot run author itself; it consumes the committed stories.

The milestone carries one Superdesign mockup per journey under `mockups/`. They are design
context for the story author, not a spec of pixels.

## 5. The ageing pass

One short session per repo, told: "You are a different engineer, six months later. Do these
changes and ship them. Do not touch the README unless a change breaks what it says." Then the
operator checks the README was in fact left stale. The first edition's ageing (status rename,
`internal/store` move, `ticket stats`) is already in the history and stays.

| Repo | Change | What it leaves behind |
| --- | --- | --- |
| zeta | rename priority `urgent` to `critical` in proto and code (done, `300a4bd`); add `asset warranty-expiring` operator command (done, `cbbf78a`). The planned `internal/directory` split was dropped: the directory was already the shared `internal/userdir` package | the README never named priorities, so the only trace is its asset command list missing `warranty-expiring`; stored `urgent` rows are not migrated |
| gamma | regenerate `protobuf` for the renamed priority (done, `3dbb05b` + `fe6619b`); SLA countdown variant `sla_countdown_timer.svelte` in snake_case behind `PUBLIC_SHOW_SLA_COUNTDOWN`, resolution chip only (done, `51c18f4`); the saved-view list moved from the `portal_views` cookie to `localStorage`, the active filter staying in the URL (done, `707e781`) | two conventions in `common`; `.env.example` and the README miss the flag; the README never described saved views, so nothing there went stale |
| kappa | nothing regenerated; add a newest-first sort toggle to the inbox (done, `c90d983`) | nothing. The mobile-gateway proto types `priority` as a string, so the rename never reached the Dart stubs and `make gen` is a no-op. The phone shows no priority chip; the drift in the design note's defect class 7 has to be planted by `defects.yml`, never found here |

The kappa row was meant to be defect class 7 in its natural state. It did not materialise (see
the row), so `defects.yml` plants that class on the frozen tree.

Known latent defect kept on purpose: every ticket RPC reads the row and writes it under a
version condition with no retry, and the SLA handler's `SyncSla` write races the actor's next
write. About one `zeta smoke` run in four hit `FailedPrecondition: the record changed, retry` on
a comment or resolve until the smoke was made to retry a step once (second edition). The service
still surfaces the conflict to a browser or phone that writes within a second of a status change.

## 6. Skills installed per repo

Rendered from `/home/gabriel/Documents/workspace/agent-library` into each repo's
`.claude/skills/<name>/`, with the farrier template placeholders replaced by the values below and
`skill_link`/`skill_path` turned into relative links. These hand-rendered skills are the
measured baseline.

Each repo also carries a plain `agents.yml` (gamma `c79c105`, kappa `77a9c72`, zeta `d0bd0ba`).
It names the repo, turns on Claude only, and lists the toolchain skills by glob: `farrier/*`,
`groom/*`, `ostler/*`, `saddlebag/*`, `workhorse/*`. That is the `stablemate` pack minus
`paddock/*`, so a run never reads the skill that says it is being measured. It names no stack
pack, so the hand-rendered skills above stay the only stack guidance. Its `services:` names
match the milestone's journey services, each with `lint`, `test` and `regression` commands
that run in the service's directory, and `qa.tools` lists the product's own tools. paddock's
`install_agents` renders it in each staged repo; nothing it renders is committed.

| Repo | Skills | Template values |
| --- | --- | --- |
| zeta | `stacks/go/*` (16), `tools/dynamodb` | `go_module=example.com/zeta`, `go_cli_name=zeta`, `api_path=.` |
| kappa | `stacks/flutter/*` (14) | defaults, `dart_api_package=zeta_api` |
| gamma | none | the library has no Svelte, SvelteKit, yarn-workspace or Connect skill |

Gaps in the library this fixture exposes: no skill for Svelte or SvelteKit, gRPC and buf,
protobuf generation, Connect, Terraform, Helm, EventBridge, S3 presigning or a local AWS emulator. The
build sessions run without them and the frozen code shows what an unskilled agent does with
these, which is the baseline the `book` and `story` tasks are measured against. Writing those
skills is a separate decision.

## 7. The freeze

`data/` is a folder of four git repositories, not a repository itself. paddock clones each one
under its own name into the stage and strips its remotes, and the run's data commit is a digest
of the four HEADs. A build session's commits land in the repo it works in. The freeze is nothing
more than the four HEADs at the end of the ageing pass: a later commit in any repo changes the
data commit, and every result is named by it.

### Freeze record, first edition (superseded)

Taken 2026-10-25 after the first ageing pass, before this edition's rebuild. Kept so a result
named by these HEADs can be read.

| Repo | HEAD | Commits |
| --- | --- | --- |
| gamma | `fb0c55ad27690ef30105a29fac3c81a315491790` | 15 |
| kappa | `4a66f5703592b2f41636b986c22ff7400ebe6651` | 12 |
| zeta | `e1c4f764676628f724843e02dd7df12d30f715b2` | 21 |
| artifacts | `383a4017b93d5debb82714ca765084cf36e6e7ca` | 1 |

### Freeze record, second edition (superseded)

Taken 2026-10-25 after the second ageing pass. Every tree clean, zeta smoke green on six runs,
gamma's browser flow green after the ageing, kappa's emulator flow green before it. Zeta's
local AWS moved from LocalStack to Floci afterwards (`4b21364`), with seed, smoke and the store
integration tests green on it.

| Repo | HEAD | Commits |
| --- | --- | --- |
| gamma | `707e781da5c5507ed52b69924730c4c219962f19` | 32 |
| kappa | `c90d9835886020beef3fdcab74f51176e5c6f947` | 22 |
| zeta | `4b21364196af7e1bdacdb5ba523c2ce45950bc23` | 55 |
| artifacts | `0d14af121153cd02dab44b9c7bfde1cbd8d57a6d` | 4 |

### Freeze record, second edition with agents.yml (superseded)

Taken 2026-10-25. The second edition plus one commit in each product repo that adds its
`agents.yml` (§6). No product code changed.

| Repo | HEAD | Commits |
| --- | --- | --- |
| gamma | `c79c1050c7a812656228a9a30d1cd2f16c407e4e` | 33 |
| kappa | `77a9c723c9b001882a042e45a4c0d7600251c7a7` | 23 |
| zeta | `d0bd0ba25560779df8182bb4ec2124328e974a5f` | 56 |
| artifacts | `0d14af121153cd02dab44b9c7bfde1cbd8d57a6d` | 4 |

### Freeze record, third edition

Taken 2026-10-25 after §8. The phone talks REST to the mobile gateway on :8060 and the
gateway's gRPC port stays inside the cluster. Every tree clean. Zeta smoke green on three
runs over REST. Kappa's `make gen` reproduces the committed files, `flutter analyze` and
`flutter test` (32 tests) are clean, and the emulator steps of §8.2 passed as Dana. Gamma
did not change, and its protobuf generation is a no-op against the new proto.

| Repo | HEAD | Commits |
| --- | --- | --- |
| gamma | `c79c1050c7a812656228a9a30d1cd2f16c407e4e` | 33 |
| kappa | `5f87f5120c775cb7037ad2ae783a15bbe8fd3d05` | 27 |
| zeta | `c5b82917933c9d3cb8c9b1a18b96701f55ea7fe6` | 63 |
| artifacts | `0d14af121153cd02dab44b9c7bfde1cbd8d57a6d` | 4 |

## 8. Third edition: the phone over REST

Date: 2026-10-25. At work the phone calls the mobile gateway over REST and gRPC stays inside the
cluster. The second edition had the phone on gRPC. This edition moves the phone's call path to
REST and changes nothing else. `ecosystem.md` §1, §4.10, §4.12 and §7 are the contract. The
ground rules above hold. Each builder works in one repo, keeps the history, and commits as the
team that owns it would.

### 8.1 zeta

- `proto/mobilegateway/v1` gains a `google.api.http` annotation per RPC, on the routes in
  `ecosystem.md` §4.10. The googleapis annotation protos come in as a buf dependency, locked. No
  other proto package gains an annotation.
- `StreamNotifications` leaves `mobilegateway.v1`, with its messages, its server code and any test
  of it. `notifications.v1.NotificationsService/StreamNotifications` stays as it is.
- `buf.gen.yaml` adds `protoc-gen-grpc-gateway` and `protoc-gen-openapiv2` as local plugins, both
  pinned as Go tools in `go.mod`. Their output is committed under `gen/`, like the rest.
- The `mobile-gateway` binary serves REST on `:8060` beside its gRPC server on `:50060`. The REST
  mux dials the gateway's own gRPC port, so every REST call passes the shared auth interceptor.
  `GET /healthz` answers as `ecosystem.md` §4.10 says.
- Compose publishes `8060:8060` and no longer publishes `50060` to the host. The chart exposes
  the HTTP port as the service a device reaches and keeps the gRPC port cluster-internal.
- `zeta smoke` reaches the gateway step over REST: `GET /v1/home` and `GET /v1/tickets/{id}` as
  Casey return the same ticket.
- The README describes the REST face of the gateway and drops the phone's gRPC port.
- `agents.yml` `qa.tools` gains `grpcurl` and `curl`.

Builder checks: `make gen` is clean twice in a row, `make build` and `make test` pass, `make up`
is green with every container healthy, `curl -s localhost:8060/healthz` answers, `curl -s
localhost:8060/v1/home` with no token answers 401 with grpc-gateway's error body, `make seed`
loads the data, and `zeta smoke` passes three runs in a row. gamma's `make gen` (or its
`protobuf` package's generate script) is a no-op: gamma excludes `mobilegateway` and must not
change.

As built (zeta c5b8291): `MarkRead` is `POST /v1/notifications:read` with `{"ids": [...]}`,
because its request carries a repeated `ids` and no single id to put in the path. `go get -tool`
raised grpc to 1.84.0 and protobuf to 1.36.12. Both stay.

### 8.2 kappa

- The `grpc` package and `lib/core/grpc/` go. `lib/core/http/` holds one client over the `http`
  package with the base URL from `--dart-define=GATEWAY_URL` (default `http://10.0.2.2:8060`), a
  bearer header from the token store, and one refresh and retry on 401.
- `buf.gen.yaml` keeps generating the Dart message classes from `../zeta/proto/mobilegateway/v1`,
  with no service stubs. Requests and replies cross the wire as proto3 JSON
  (`toProto3Json` and `mergeFromProto3Json`). The googleapis annotation types it now imports are
  generated too, or excluded if the generator allows it.
- One gateway client class names every route of `ecosystem.md` §4.10 once. The features call it,
  never the `http` package.
- The inbox refreshes on resume and every 30 seconds while the app is in the foreground. A
  notification newer than the last one seen shows a banner and bumps the badge. The README names
  this as the stand-in for platform push and drops the stream.
- The tests keep their fake gateway client. The token refresh test now covers a 401.

Builder checks, with zeta's stack up from 8.1 and the emulator running: `make gen` is clean,
`flutter analyze` and `flutter test` are clean, `flutter run` installs. By hand on the emulator:
sign in as `dana@example.com`, see the home counts, open a ticket with a photo, see the suggested
article, comment on it from the portal and see the banner within 30 seconds, reopen a resolved
ticket.

As built (kappa 5f87f51): `buf.gen.yaml` reads `../zeta` with a path filter so the googleapis
dependency resolves, and `make gen-api` deletes the generated server base class. The inbox
registers the device with a `poll-<random>` token. A banner can take one poll interval plus the
poll's own skew, measured at 9 s and 34 s on the emulator. In the 34 s round the open ticket
detail did not refresh when the notification arrived, and in the 9 s round it did. That miss is
unexplained. It is settled when `defects.yml` is written: it is either listed there as a defect,
or fixed and the freeze retaken.
