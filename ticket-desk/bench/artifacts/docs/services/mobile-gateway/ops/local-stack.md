---
type: runbook
slug: local-stack
title: Local stack
---
# Local stack

Brings up the [mobile gateway](../http/mobile-gateway.md) on http://127.0.0.1:47080 from a clean
checkout of `zeta`, with every service it calls, on a machine that has only a shell, git, curl
and python3. The steps fetch the Go toolchain, build the desk's binaries, fetch an AWS emulator,
then start the identity provider, the AWS resources, the seven domain services, the sample data
and last the gateway. Each step runs from the root of the `zeta` checkout and keeps its tools,
logs and process ids under `$HOME/.cache/zeta-mobile-gateway-book`.

The stack keeps everything in memory, so each bring-up starts from the seed alone: the six
accounts of [The caller](../concepts/caller.md#the-seeded-accounts), fourteen tickets, twelve
devices, eight articles and three attachments. No dispatcher, scanner, SLA clock or stream reader
runs, so nothing changes behind a claim's back: an inbox stays as the claims fill it, and a new
upload stays `pending`.

The gateway is ready when `GET /healthz` answers `"status":"SERVING"`.

- driver: http
- environment: [Local](local.md)
- surfaces: [Mobile gateway REST API](../http/mobile-gateway.md)
- entry-url: http://127.0.0.1:47080
- health-path: /healthz
- identity: mobile-gateway
- reuse: never
- boot-timeout: 5400
- health-timeout: 120
- working-directory: repo://zeta/
- stop: S="$HOME/.cache/zeta-mobile-gateway-book"; for f in "$S"/pids/*.pid; do [ -e "$f" ] || continue; kill "$(cat "$f")" 2>/dev/null; rm -f "$f"; done

## Steps

### clear-old-copy

Stops what an earlier bring-up of this book left running, then makes sure no one else answers on
the stack's ports.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; mkdir -p "$S/pids" "$S/logs" "$S/bin"; for f in "$S"/pids/*.pid; do [ -e "$f" ] || continue; kill "$(cat "$f")" 2>/dev/null; rm -f "$f"; done; sleep 2; for p in 47566 47900 47901 47051 47052 47053 47054 47055 47056 47057 47060 47080 47151 47152 47153 47154 47155 47156 47157 47160; do curl -s -o /dev/null -m 2 "http://127.0.0.1:$p/"; [ $? -eq 7 ] || { echo "port $p already answers, and it belongs to someone else" >&2; exit 1; }; done
- timeout: 120

### go-toolchain

Fetches the newest Go release once. The module asks for Go 1.27.0 or later.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; if [ ! -x "$S/go/bin/go" ]; then case "$(uname -m)" in x86_64|amd64) a=amd64;; aarch64|arm64) a=arm64;; *) echo "no Go build for $(uname -m)" >&2; exit 1;; esac; v=$(curl -fsSL 'https://go.dev/VERSION?m=text' | head -n 1) || exit 1; curl -fsSL "https://go.dev/dl/$v.linux-$a.tar.gz" | tar -xz -C "$S" || exit 1; fi; "$S/go/bin/go" version
- timeout: 900

### build

Builds the desk's binaries from this checkout, and grpcurl, which the fixtures use to act as an
agent.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; export PATH="$S/go/bin:$PATH"; for c in zeta oidc-mock ticket user notifications asset sla knowledge attachment mobile-gateway; do go build -buildvcs=false -o "$S/bin/zeta-$c" "./cmd/$c" || exit 1; done; [ -x "$S/bin/grpcurl" ] || GOBIN="$S/bin" go install github.com/fullstorydev/grpcurl/cmd/grpcurl@v1.9.3
- timeout: 2400

### aws-emulator

Fetches uv and the moto AWS emulator once, then starts moto for DynamoDB, S3, EventBridge and SQS.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; if [ ! -x "$S/venv/bin/moto_server" ]; then curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$S/uv" sh >&2 || exit 1; "$S/uv/uv" venv --python 3.12 "$S/venv" || exit 1; "$S/uv/uv" pip install --python "$S/venv/bin/python" 'moto[server]>=5.1' || exit 1; fi; setsid nohup "$S/venv/bin/moto_server" -H 127.0.0.1 -p 47566 >"$S/logs/moto.log" 2>&1 </dev/null & echo $! >"$S/pids/moto.pid"; for i in $(seq 60); do curl -s -o /dev/null http://127.0.0.1:47566/moto-api/ && exit 0; sleep 1; done; echo "the AWS emulator did not answer on 47566" >&2; exit 1
- timeout: 900

### identity-provider

Starts the desk's OIDC mock, which signs tokens for the six seeded accounts.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; OIDC_MOCK_ADDR=127.0.0.1:47900 OIDC_MOCK_ISSUER=http://127.0.0.1:47900 OIDC_MOCK_AUDIENCE=zeta HEALTH_ADDR=127.0.0.1:47901 setsid nohup "$S/bin/zeta-oidc-mock" serve >"$S/logs/oidc-mock.log" 2>&1 </dev/null & echo $! >"$S/pids/oidc-mock.pid"; for i in $(seq 30); do curl -fs -o /dev/null http://127.0.0.1:47900/healthz && exit 0; sleep 1; done; echo "the identity provider did not answer on 47900" >&2; exit 1
- timeout: 120

### environment-file

Writes the settings every desk process of this stack reads: the emulator, the identity
provider, the shared service token and where each domain service listens.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; printf '%s\n' AWS_ENDPOINT_URL=http://127.0.0.1:47566 AWS_REGION=us-east-1 AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_EC2_METADATA_DISABLED=true S3_BUCKET_ATTACHMENTS=attachments S3_PUBLIC_ENDPOINT=http://127.0.0.1:47566 EVENT_BUS_NAME=ticket-desk OIDC_ISSUER=http://127.0.0.1:47900 OIDC_AUDIENCE=zeta SERVICE_TOKEN=mobile-gateway-book-service-token COMPANY_TZ=Europe/Paris LOG_LEVEL=info TICKET_API_ADDR=127.0.0.1:47051 USER_API_ADDR=127.0.0.1:47052 NOTIFICATIONS_API_ADDR=127.0.0.1:47053 ASSET_API_ADDR=127.0.0.1:47054 SLA_API_ADDR=127.0.0.1:47055 KNOWLEDGE_API_ADDR=127.0.0.1:47056 ATTACHMENT_API_ADDR=127.0.0.1:47057 MOBILE_GATEWAY_API_ADDR=127.0.0.1:47060 >"$S/stack.env"
- timeout: 30

### aws-resources

Creates the tables, the attachment bucket, the event bus, the queues and the rules.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; set -a; . "$S/stack.env"; set +a; "$S/bin/zeta-zeta" setup
- timeout: 300

### domain-services

Starts the seven domain services the gateway calls and waits until each one's health route
answers.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; set -a; . "$S/stack.env"; set +a; for s in ticket:47051 user:47052 notifications:47053 asset:47054 sla:47055 knowledge:47056 attachment:47057; do n=${s%%:*}; p=${s##*:}; GRPC_ADDR=127.0.0.1:$p HEALTH_ADDR=127.0.0.1:$((p+100)) setsid nohup "$S/bin/zeta-$n" serve >"$S/logs/$n.log" 2>&1 </dev/null & echo $! >"$S/pids/$n.pid"; done; for p in 47151 47152 47153 47154 47155 47156 47157; do ok=; for i in $(seq 30); do curl -fs -o /dev/null "http://127.0.0.1:$p/healthz" && { ok=1; break; }; sleep 1; done; [ -n "$ok" ] || { echo "the service with health port $p did not come up" >&2; exit 1; }; done
- timeout: 300

### seed

Loads the sample data set through the domain services' own code.

- kind: prepare
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; set -a; . "$S/stack.env"; set +a; "$S/bin/zeta-zeta" seed
- timeout: 300

### gateway

Starts the gateway: gRPC on 47060, REST on 47080.

- kind: service
- run: S="$HOME/.cache/zeta-mobile-gateway-book"; set -a; . "$S/stack.env"; set +a; echo $$ >"$S/pids/mobile-gateway.pid"; GRPC_ADDR=127.0.0.1:47060 HTTP_ADDR=127.0.0.1:47080 HEALTH_ADDR=127.0.0.1:47160 exec "$S/bin/zeta-mobile-gateway" serve
- health: curl -fsS http://127.0.0.1:47080/healthz | grep -q '"status":"SERVING"'
