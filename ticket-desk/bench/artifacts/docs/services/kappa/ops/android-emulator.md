---
type: runbook
slug: android-emulator
title: Ticket Desk on an Android emulator
---
# Ticket Desk on an Android emulator

- driver: mobile
- environment: [Local Android emulator stack](environment-local.md)
- surfaces:
  - [Sign in](../gui/screens/sign-in.md)
  - [Home](../gui/screens/home.md)
  - [My tickets](../gui/screens/ticket-list.md)
  - [New ticket](../gui/screens/new-ticket.md)
  - [Ticket](../gui/screens/ticket-detail.md)
  - [Help centre](../gui/screens/help.md)
  - [Article](../gui/screens/article.md)
  - [My devices](../gui/screens/devices.md)
  - [Report a problem](../gui/screens/report-problem.md)
  - [Inbox](../gui/screens/inbox.md)
  - [Settings](../gui/screens/settings.md)
- bundle-id: com.example.kappa
- launch-screen: [Sign in](../gui/screens/sign-in.md)
- reuse: never
- stop: docker compose -p kappa-okf -f "$HOME/.cache/kappa-okf/compose.json" down -v --remove-orphans

The runbook brings up a private copy of the zeta backend under the compose project
`kappa-okf`, on three free host ports. The copy is torn down and seeded again on every run, so
no scenario sees what an earlier run left. The app is built against those ports, through the
emulator's alias `10.0.2.2` for the host.

The state the steps share lives in `$HOME/.cache/kappa-okf`: the fetched Flutter SDK and JDK,
the chosen ports in `ports.env`, and the generated compose file `compose.json`.

The zeta checkout sits beside this repository, at `../zeta` from its root. The compose file
the runbook generates from it publishes only three ports: the mobile gateway's 8060, the mock
OIDC issuer's 9000 and the storage emulator's 4566. Storage presigns URLs on
`localhost:<storage port>`, which the app rewrites to the gateway's host. The seed is zeta's own
`seed` command, run in the `setup` image. It creates the customer Dana Customer
(`dana@example.com`), whom the [Signed-in customer](../fixtures/signed-in-customer.md) fixture
signs in with the Maestro flow [sign-in-dana.yaml](sign-in-dana.yaml).

The gateway is the backend the app calls. Its `GET /healthz` route answers once it is ready.
Every other zeta service starts in the background before it.

## Steps

### fetch-tools

- kind: prepare
- run: set -e; C="$HOME/.cache/kappa-okf"; mkdir -p "$C"; if [ ! -x "$C/flutter/bin/flutter" ]; then rm -rf "$C/flutter"; git clone --depth 1 -b stable https://github.com/flutter/flutter.git "$C/flutter"; fi; if [ ! -x "$C/jdk/bin/java" ]; then rm -rf "$C/jdk" "$C/jdk.tgz"; curl -fsSL -o "$C/jdk.tgz" https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse; mkdir -p "$C/jdk"; tar -xzf "$C/jdk.tgz" -C "$C/jdk" --strip-components=1; rm -f "$C/jdk.tgz"; fi; JAVA_HOME="$C/jdk" "$C/flutter/bin/flutter" --disable-analytics >/dev/null 2>&1 || true; JAVA_HOME="$C/jdk" "$C/flutter/bin/flutter" --version >&2
- timeout: 3600

### choose-ports

- kind: prepare
- run: set -e; C="$HOME/.cache/kappa-okf"; python3 -c 'import socket; s=[socket.socket() for _ in range(3)]; [x.bind(("127.0.0.1",0)) for x in s]; p=[x.getsockname()[1] for x in s]; print("GATEWAY_PORT=%d\nOIDC_PORT=%d\nSTORAGE_PORT=%d" % tuple(p))' > "$C/ports.env"; cat "$C/ports.env" >&2

### compose-file

- kind: prepare
- run: set -e; C="$HOME/.cache/kappa-okf"; . "$C/ports.env"; docker compose -f ../zeta/docker-compose.yml config --format json | python3 -c 'import json,sys; c=json.load(sys.stdin); g,o,s=sys.argv[1:4]; pub={"mobile-gateway-api":(8060,g),"oidc-mock":(9000,o),"floci":(4566,s)}; [v.pop("ports",None) for v in c["services"].values()]; [c["services"][k].__setitem__("ports",[{"target":t,"published":p,"protocol":"tcp"}]) for k,(t,p) in pub.items()]; [v["environment"].__setitem__("S3_PUBLIC_ENDPOINT","http://localhost:"+s) for v in c["services"].values() if "S3_PUBLIC_ENDPOINT" in (v.get("environment") or {})]; c.pop("name",None); [n.pop("name",None) for key in ("networks","volumes") for n in (c.get(key) or {}).values() if isinstance(n,dict) and not n.get("external")]; json.dump(c,open(sys.argv[4],"w"))' "$GATEWAY_PORT" "$OIDC_PORT" "$STORAGE_PORT" "$C/compose.json"

### backend

- kind: prepare
- run: set -e; C="$HOME/.cache/kappa-okf"; F="$C/compose.json"; docker compose -p kappa-okf -f "$F" down -v --remove-orphans >&2; docker compose -p kappa-okf -f "$F" up -d --build --wait $(docker compose -p kappa-okf -f "$F" config --services | grep -vx mobile-gateway-api) >&2; docker compose -p kappa-okf -f "$F" run --rm --no-deps setup seed >&2
- timeout: 1800

### boot-emulator

- kind: prepare
- run: adb devices | grep -q '^emulator-5580' || nohup emulator -avd kappa -port 5580 -read-only -no-window -no-audio -no-snapshot -no-boot-anim >/dev/null 2>&1 &
- timeout: 60

### wait-for-boot

- kind: prepare
- run: adb -s emulator-5580 wait-for-device && until [ "$(adb -s emulator-5580 shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; do sleep 2; done
- timeout: 600

### install-app

- kind: prepare
- run: set -e; C="$HOME/.cache/kappa-okf"; . "$C/ports.env"; export JAVA_HOME="$C/jdk" PATH="$C/flutter/bin:$PATH"; flutter build apk --debug --dart-define=GATEWAY_URL=http://10.0.2.2:$GATEWAY_PORT --dart-define=OIDC_ISSUER=http://10.0.2.2:$OIDC_PORT --dart-define=OIDC_CLIENT_ID=kappa >&2; adb -s emulator-5580 install -r build/app/outputs/flutter-apk/app-debug.apk >&2
- working-directory: repo://kappa/
- timeout: 2400

### gateway

- kind: service
- run: docker compose -p kappa-okf -f "$HOME/.cache/kappa-okf/compose.json" up --no-deps mobile-gateway-api
- timeout: 600
- health: . "$HOME/.cache/kappa-okf/ports.env" && curl -fsS "http://localhost:$GATEWAY_PORT/healthz"
