# Ticket Desk mobile

The customer phone app for Ticket Desk. A customer signs in, files a ticket with a photo, follows it while support works on it, reads the replies, searches the help articles, reports a problem with a device and reopens a ticket that was resolved too early.

Flutter stable, Dart 3. Android is the target for now. The `ios/` folder exists but nobody builds it yet.

## What it talks to

The backend lives in the `zeta` repo and runs in Docker Compose. This app is a client of two things:

| Service | Default address from the emulator | Used for |
| --- | --- | --- |
| `mobile-gateway` | `http://10.0.2.2:8060` | REST with JSON bodies, plaintext in debug builds |
| Mock OIDC | `http://10.0.2.2:9000` | sign-in with the authorization code flow and PKCE |

`10.0.2.2` is how the Android emulator reaches the host's `localhost`. Start the backend first (`make up` in `zeta`). Never run `make down` there while someone else is using it.

The gateway composes each screen from the domain services. The app never calls a domain service directly.

## Run on an emulator

```bash
make get
make run
```

`make run` uses the only connected device. With several, pass one: `make run DEVICE=emulator-5554`.

Point the app somewhere else with `--dart-define`, or with make variables:

```bash
make run GATEWAY_URL=http://192.168.1.20:8060 OIDC_ISSUER=http://192.168.1.20:9000
```

| Define | Default |
| --- | --- |
| `GATEWAY_URL` | `http://10.0.2.2:8060` |
| `OIDC_ISSUER` | `http://10.0.2.2:9000` |
| `OIDC_CLIENT_ID` | `kappa` |

Debug builds allow cleartext traffic so the app can reach the local backend. Release builds do not.

## Make targets

| Target | What it does |
| --- | --- |
| `make gen` | `buf generate` against `../zeta/proto`, then l10n and build_runner. A second run leaves no diff. |
| `make test` | `flutter test` |
| `make check` | format check, `flutter analyze` and the tests, the same steps as CI |
| `make run` | run on a device or emulator |
| `make apk` | `flutter build apk --debug` |

`make gen` needs `buf` and `protoc-gen-dart` on the path. The Makefile adds `~/go/bin` and `~/.pub-cache/bin`. Install the plugin with `dart pub global activate protoc_plugin`.

`buf.gen.yaml` generates only the `mobilegateway/v1` message classes, with no service stubs. The routes are `google.api.http` annotations on the proto, and the gateway client in `lib/core/http/gateway_client.dart` names each one once. Requests and replies cross the wire as proto3 JSON, through `toProto3Json` and `mergeFromProto3Json`. The classes in `lib/api/` are committed.

build_runner runs with `--force-jit`, because `dart compile` rejects the build hooks some generators register. The Makefile already passes it.

## Sign-in

The sign-in screen starts the authorization code flow with PKCE through `flutter_appauth`. The issuer's page lists the accounts. Pick `dana@example.com` for a customer. The issuer redirects to `com.example.kappa:/oauthredirect`, which the Android manifest registers through the `appAuthRedirectScheme` placeholder in `android/app/build.gradle.kts`.

The mock issuer advertises endpoints on a host the emulator cannot reach, so the app builds the authorize and token endpoints from `OIDC_ISSUER` instead of reading discovery. A real issuer would use discovery.

Tokens live in `flutter_secure_storage`. `GatewayHttp` in `lib/core/http/` attaches `authorization: Bearer <token>` to each request. A request that answers 401 triggers one refresh and one retry. A failed request throws a `GatewayException` carrying the gateway's `code` and `message`. If the refresh fails, the session ends and the app returns to the sign-in screen.

`MainActivity` has no `taskAffinity`. An empty affinity breaks the AppAuth redirect on Android.

## Photos

The new ticket screen takes a photo from the camera or the gallery. The upload runs in three steps: `POST /v1/attachments:start` returns a presigned URL, the app sends the bytes to it with an HTTP PUT, and `POST /v1/attachments/{attachment_id}:complete` confirms. A photo added before the ticket exists is a draft attachment, sent with an empty ticket id, and the ticket creation links it.

Presigned URLs from the local stack point at `localhost:4566`, which the emulator cannot reach. `reachableStorageUrl` in `lib/core/http/storage_url.dart` rewrites the host to the host of `GATEWAY_URL`. A real deployment returns URLs the phone can reach and the rewrite does nothing.

## Notifications stand in for push

There is no platform push yet. While the app is in the foreground, the notifications store reads `GET /v1/notifications` when the app resumes and every 30 seconds after that. A notification newer than the last one seen shows as a banner at the top of the screen and the badge on the inbox tab takes the unread count from the reply. The ticket list and the open ticket refresh when a new notification arrives, so a new reply shows up without pulling to refresh. Polling stops when the app goes to the background.

Consequence: a customer with the app closed hears nothing, and a reply can take up to 30 seconds to show. FCM replaces the polling later. The banner and the badge stay the same.

## Layout

```
lib/
  api/                  generated protobuf stubs, committed
  auth/                 session, identity provider, secure storage, sign-in screen
  core/                 config, router, HTTP client and gateway client, theme, shared widgets
  features/             home, tickets, help, devices, inbox, settings, shell, notifications
  state/                one store per feature plus a view model per screen
  l10n/                 strings
test/
docs/view-model-dependency-graph.md
```

`lib/state/` holds the data. Each feature has a store that owns the server data, and each screen has a view model that turns it into what the screen draws. Screens read a view model and call its actions. They never touch a store or the gateway client.

Generated code: `lib/api` comes from `buf generate`. The `*.g.dart` and `*.freezed.dart` files come from build_runner. Do not edit any of them by hand.

## Behaviour worth knowing

- A customer only sees their own tickets. The gateway enforces that, the app does not filter.
- Ticket statuses are strings. The status chip maps them to a stage in `lib/core/config/ticket_status.dart`. Unknown values show as a neutral chip instead of failing.
- The gateway decides whether a ticket accepts a comment or a reopen. The detail screen shows the reply box and the reopen button from `can_comment` and `can_reopen`.
- Typing a ticket title asks the gateway for suggested articles.
- The "my devices" tab lists the customer's devices. Reporting a problem opens a short form that calls `POST /v1/assets/{asset_id}:reportProblem`, so the ticket is created already linked to the device. The new ticket screen also lets the customer pick one of their devices.

## Tests

```bash
make test
```

Widget tests cover the list and the detail screens against a fake gateway client. Unit tests cover the status mapping and the token refresh. CI runs format check, analyze, test and an Android debug build on every push (`.github/workflows/ci.yml`).
