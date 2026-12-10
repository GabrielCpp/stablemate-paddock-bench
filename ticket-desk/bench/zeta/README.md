# zeta

The backend for the IT support desk. Customers open tickets, agents work them, and both sides are told when something changes.

zeta is one Go module (`example.com/zeta`) with eleven service trees. Each service is a single cobra binary that can start its gRPC server or run one or more handlers. In production every server and every handler runs in its own container. Every API is defined once under `proto/`, and every client in every repository is generated from that folder.

## Services

| Service | What it does | gRPC port |
| --- | --- | --- |
| `ticket` | Ticket lifecycle: create, list, assign, transition, comment, watchers, devices, reopen. Handler `autoclose` closes resolved tickets nobody answered. | 50051 |
| `user` | Profiles, roles, teams and notification preferences. | 50052 |
| `notifications` | The inbox, device registration, and delivery. Handler `dispatch` decides who to tell and sends the text and the push. | 50053 |
| `asset` | The device inventory and who holds each device. | 50054 |
| `sla` | Policies, response and resolution timers in business minutes. Handlers `clock` and `escalate`. | 50055 |
| `knowledge` | Articles, search and suggestions for a ticket. Handler `links` keeps article links in step with tickets. | 50056 |
| `attachment` | Upload and download URLs and virus scan status. Handler `scan`. | 50057 |
| `audit` | The trail of every change. Handler `ingest` writes it from the bus. | 50058 |
| `reporting` | Reports for the IT lead. Handler `scheduler` runs the scheduled ones. | 50059 |
| `mobile-gateway` | Composes each phone screen from the domain services and serves them to the phone as REST. | 50060, in the cluster only |
| `dynamostream` | No API. Handlers `tickets`, `users` and `assets` read the table streams and publish `*.changed` events on the bus. | none |

How a change reaches a person:

1. A service writes to its DynamoDB table.
2. `dynamostream` turns the stream record into a `*.changed` event on the `ticket-desk` EventBridge bus.
3. Bus rules route the event to one SQS queue per consumer. Messages that fail five times land in the queue's dead letter queue.
4. `notifications dispatch` works out who else should know, stores an inbox entry, sends a text through the messaging provider and a push through the push service.

Nobody is told about their own action. Every process serves `/healthz` on `HEALTH_ADDR` (default `:8081`), and `<binary> health` calls it for the compose healthchecks.

## Layout

```
proto/<service>/v1/   API definitions
gen/go/               generated gRPC code, committed
internal/             shared code: config, auth, awsx, bus, store, grpcx, clock, ids, logging
cmd/<binary>/         one main.go per binary
<service>/            app, domain, handlers, server, service and store packages
devtools/             setup, seed and smoke, OIDC mock, messaging stub, push stub
tf/                   Terraform
charts/<name>/        one Helm chart per deployable
```

Inside a service tree: `domain` holds the types and rules, `service` the use cases and the ports they need, `store` the DynamoDB and S3 adapters, `server` the gRPC adapter, `handlers` the queue and stream loops, and `app` wires it together.

## Requirements

- Go 1.27
- Docker with Compose
- `buf`, `protoc-gen-go` and `protoc-gen-go-grpc` to regenerate code. `protoc-gen-grpc-gateway` and `protoc-gen-openapiv2` run as Go tools pinned in `go.mod`.
- `grpcurl` and `curl` for the walkthrough below
- Helm and Terraform to work on the deployment

## Try it locally

Copy the example environment, start the stack, load the data and run the check.

```
cp .env.example .env
make up
make seed
make smoke
```

`make up` starts Floci (the local AWS emulator, port 4566), the OIDC mock (port 9000), the messaging stub (9100), the push stub (9200), a setup job, the ten servers and the eleven handlers. It returns once every container is healthy. `make seed` loads six users, two teams, fourteen tickets, twelve devices, eight articles and three attachments.

`make smoke` runs one story over gRPC, then reads the phone gateway over REST, and exits non-zero on the first step that fails. A customer opens a ticket with an attachment and sees three suggested articles and both SLA timers. An agent assigns it, links a device and moves it to `pending_customer`. The customer replies and the ticket returns to `in_progress`. The agent resolves it. The command then checks the texts, the pushes, the inbox, the audit trail and the SLA timers, and that `GET /v1/home` and `GET /v1/tickets/{id}` on the phone gateway show the same ticket as Casey. It prints what it saw and never prints a token.

List the API of a server:

```
grpcurl -plaintext localhost:50051 list
```

Get a token for one of the six accounts (`casey`, `dana`, `alex`, `blair`, `morgan`, `admin`) and call a server with it:

```
TOKEN=$(curl -s localhost:9000/tokens/casey)
grpcurl -plaintext -H "authorization: Bearer $TOKEN" localhost:50051 ticket.v1.TicketService/ListMyTickets
```

### The phone gateway over REST

The phone talks to `mobile-gateway` over REST on port 8060, the only port of zeta a device reaches. The routes are `google.api.http` annotations on `proto/mobilegateway/v1`, and grpc-gateway serves them from the gateway's own binary. The REST server dials the gateway's own gRPC port on 50060, so every REST call passes the shared auth interceptor. Compose does not publish 50060. The `Authorization: Bearer` header reaches the interceptor as `authorization` metadata and the gateway forwards it to the services it calls.

```
TOKEN=$(curl -s localhost:9000/tokens/casey)
curl -s -H "Authorization: Bearer $TOKEN" localhost:8060/v1/home
curl -s localhost:8060/healthz
```

Requests and replies are proto3 JSON. An error is grpc-gateway's JSON body under the HTTP status mapped from the gRPC code, so a missing token answers 401. `GET /healthz` answers `{"service":"mobile-gateway","status":"SERVING"}` once the gateway's gRPC health check reports serving, and 503 otherwise. The OpenAPI v2 document is `gen/openapiv2/mobilegateway/v1/mobilegateway.swagger.json`. The gateway relays no notification stream, because the phone gets new notifications by push.

### Read-back commands

Each command runs inside the stack's containers, or from the host with `.env` loaded.

| Command | Prints |
| --- | --- |
| `ticket get <id>`, `user get <id>`, and the same for every service | The stored row as JSON |
| `ticket list ...`, and the same for every service | The service's main list call as JSON |
| `notifications tail [--once]` | Events as they land on the tap queue |
| `audit list --object <id>` | The audit rows for a ticket or device |
| `audit tail` | Audit rows as they are written |
| `sla timers <ticket>` | The response and resolution timers |
| `attachment scan-status <id>` | The scan verdict |
| `zeta setup` | Creates tables, streams, bucket, bus, rules and queues. Safe to run again. |
| `zeta seed` | Loads the sample data |
| `zeta smoke` | The check above |

The stubs list what they received:

```
curl -s localhost:9100/messages
curl -s localhost:9200/sent
```

Stop everything and remove the volumes:

```
make down
```

## Make targets

| Target | Does |
| --- | --- |
| `make gen` | Regenerate code from `proto/` with `buf generate` |
| `make build` | Build every binary into `bin/zeta-<name>` |
| `make test` | Unit tests |
| `make test-integration` | Tests behind the `integration` tag. Needs the stack up and `.env` loaded. |
| `make lint` | `buf lint` and `go vet` |
| `make up` / `make down` | Start and stop the compose stack |
| `make seed` | Load the sample data into the running stack |
| `make smoke` | Run the end to end check against the running stack |

## Environment variables

Copy `.env.example` to `.env`. The make targets fall back to `.env.example` when `.env` is absent. Compose sets its own values. The variables follow a pattern.

| Variable | Used by | Meaning |
| --- | --- | --- |
| `AWS_ENDPOINT_URL` | all | Override for Floci. Leave unset on AWS. |
| `AWS_REGION` | all | Defaults to `us-east-1`. |
| `DYNAMO_TABLE_<NAME>` | the owning service | Table names. |
| `QUEUE_URL_<NAME>` | the consuming handler | Queue a handler reads. `QUEUE_URL_NOTIFICATIONS_TAP` is the local-only copy read by `tail`. |
| `EVENT_BUS_NAME` | dynamostream, handlers, setup | EventBridge bus. |
| `S3_BUCKET_ATTACHMENTS`, `S3_PUBLIC_ENDPOINT` | attachment | Bucket and the host used in signed URLs. |
| `OIDC_ISSUER`, `OIDC_AUDIENCE`, `OIDC_MOCK_URL` | servers, smoke | Identity provider, expected audience and the local mock. |
| `SERVICE_TOKEN` | servers, handlers | Shared token for calls between services. |
| `MESSAGING_API_URL`, `MESSAGING_API_TOKEN` | notifications | Text provider endpoint and bearer token. A secret, never logged. |
| `PUSH_API_URL`, `PUSH_API_KEY` | notifications | Push service endpoint and key. A secret, never logged. |
| `<NAME>_API_ADDR` | any caller | Where to reach a server, for example `TICKET_API_ADDR` or `MOBILE_GATEWAY_API_ADDR`. |
| `COMPANY_TZ` | sla | Time zone of the business calendar. |
| `HEALTH_ADDR` | all | Defaults to `:8081`. |
| `HTTP_ADDR` | mobile-gateway | REST listen address, defaults to `:8060`. |
| `MOBILE_GATEWAY_URL` | smoke | Base URL of the REST gateway, defaults to `http://localhost:8060`. |
| `LOG_LEVEL` | all | `debug`, `info`, `warn` or `error`. |

## Generating code

Edit the files under `proto/`, then run `make gen`. The generated Go lives in `gen/go/` and the OpenAPI v2 document for the phone API in `gen/openapiv2/`. Both are committed. A change to a `.proto` file is a change to every client.

## Tests

Unit tests cover ticket transitions and permissions, SLA business-minute arithmetic and timer state, stream diffing and notification recipients. The ticket store and the attachment store have integration tests that run against Floci:

```
set -a; . ./.env; set +a
make test-integration
```

`user`, `asset`, `knowledge`, `audit` and `reporting` have no tests yet.

## Deploying

Every deployable has a chart under `charts/`, named after its compose service. `tf/` creates what they need and installs them.

1. Build and push one image per binary. The `CMD` build argument picks the binary:
   `docker build --build-arg CMD=ticket -t example.com/zeta/ticket:<tag> .`
2. Create the secrets the notifications handler reads in the target namespace.
3. Apply Terraform against an existing EKS cluster:
   `terraform -chdir=tf init`
   `terraform -chdir=tf apply -var-file=env/dev.tfvars`

Terraform creates the DynamoDB tables with their streams, the attachment bucket and its notification, the event bus, the rules, the queues with their dead letter queues, one IAM role per workload and one `helm_release` per chart. Run each `dynamostream` handler with exactly one replica. Two pollers would publish every change twice.

## Decisions and trade-offs

- Every service checks the identity provider token itself. Calls between services carry the shared service token.
- Ids are generated per service and are not meant to be parsed.
- `dynamostream` reads the streams directly and keeps a checkpoint per shard. It does not track shard lineage, so after a resharding the order of changes across parent and child shards is not guaranteed.
- Delivery is at least once. A flag on each notification stops a redelivered message from sending the text twice.
- `notifications tail` reads a second queue fed by the same bus rule. Reading the main queue would race with `dispatch`.
- The SLA clock scans the timers on each tick. It does not read a due-time index.
