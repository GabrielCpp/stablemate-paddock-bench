# Ticket Desk: the ecosystem

The system as it stands. Three repositories, one identity provider, one messaging provider, one
push provider, DynamoDB with streams, S3, and an EventBridge bus with SQS queues behind it. This
document is the contract the three teams work against. Every API below is defined once, as
protobuf under `zeta/proto`, and every client in every repository is generated from that folder.

## 1. Who calls whom

```
browser ──HTTP──▶ SvelteKit server (gamma: customer-ui, it-portal) ──gRPC──▶ zeta domain services
phone   ──HTTP──▶ zeta mobile-gateway (REST) ──────────────────────gRPC──▶ zeta domain services
                                        zeta domain services ──events──▶ EventBridge ──▶ SQS ──▶ zeta handlers
```

- The **browser never calls zeta.** Each Svelte 5 app is a SvelteKit application. Its `load`
  functions, form actions and `+server.ts` endpoints run on the Node server and call the domain
  services over gRPC with the TypeScript clients generated from `zeta/proto`. The server holds the
  user's OIDC tokens in a server-side session behind an HttpOnly cookie and forwards the access
  token as gRPC metadata on every call.
- The **phone calls one service**, `mobile-gateway`, over REST: JSON over HTTP. The routes are
  `google.api.http` annotations on `zeta/proto/mobilegateway/v1`, and grpc-gateway serves them
  from the gateway's own binary, in front of its gRPC server. The phone's message classes are
  Dart generated from that proto folder and mapped to and from the proto3 JSON the gateway
  speaks. The gateway plays for the phone the part the SvelteKit server plays for the web: one
  round trip per screen, aggregation across domain services, no domain service exposed to the
  device. It forwards the phone's access token to the services it calls.
- **gRPC stays inside the cluster.** Every domain service port and the gateway's own gRPC port
  are cluster-internal. The gateway's REST port is the only zeta port a device reaches.
- **Domain services call each other synchronously only to read a reference they do not own**:
  `ticket.LinkAsset` asks `asset`, `attachment` asks `ticket` who may see an owner object, `sla`
  reads the ticket and writes its due times back through `ticket.SyncSla`, `reporting` reads from
  `ticket`, `user` and `sla`. Every state change crosses service boundaries as an event on the
  bus.
- **Every gRPC server verifies the caller's OIDC access token itself** with a shared interceptor
  (`internal/auth`): JWKS from the issuer, `sub`, `email` and `role` into the request context.
  Gateways forward tokens; they do not mint them. The `role` claim is a hint: `user` is the
  authority on roles and every service that gates on role reads `user.GetMe` once per request
  through a short in-process cache.

## 2. Identity

One OIDC issuer. Locally it is `oidc-mock` in zeta with these fixed accounts:

| Login | Role | Team |
| --- | --- | --- |
| `casey@example.com` | customer | |
| `dana@example.com` | customer | |
| `alex@example.com` | agent | `workplace` |
| `blair@example.com` | agent | `network` |
| `morgan@example.com` | agent, team lead | `workplace` |
| `admin@example.com` | admin | |

The mock implements discovery, JWKS, the authorization-code flow with PKCE (`GET /authorize`
renders a page listing the accounts, a click issues a code), `POST /token` for `code` and
`refresh_token` grants, `GET /userinfo`, plus the dev shortcut `GET /tokens/{login}` that prints a
raw access token for `grpcurl`. Access tokens live fifteen minutes, refresh tokens a day.

A user record is created in `user` on first sight of a new `sub`. Roles are `customer`, `agent`,
`admin`. Agents belong to zero or one team. A team has a lead.

## 3. The domain

**Ticket.** id (`TD-<n>`, sequential), title, description, category (`hardware`, `software`,
`access`, `network`, `other`), priority (`low`, `normal`, `high`, `critical`), status, customer,
assignee (agent or none), team (or none), tags, watchers (users who get told about changes without
being a party), linked assets, linked articles, comments (public or internal; a customer never
sees an internal comment), attachments, history (every field change with actor and time), SLA
state (first-response due, resolution due, breached flags), created, updated.

Status machine: `open → triaged → in_progress → pending_customer → resolved → closed`, with
`pending_customer → in_progress` when the customer comments, `resolved → open` through
`ReopenTicket` within the reopen window, `resolved → closed` by the autoclose handler after the
close window, and `* → cancelled` through `CancelTicket` by an agent. `TransitionTicket` itself
never reaches `cancelled` or reopens. A critical ticket created by an agent on a customer's behalf
starts `in_progress` with the creator assigned. Who may do what is in §5. Every write to a
ticket is conditional on the version it read; a write that loses the race fails with
`FailedPrecondition: the record changed, retry`, and the caller retries.

**Asset.** id (`AS-<n>`), tag (the sticker on the device), kind (`laptop`, `monitor`, `phone`,
`peripheral`, `license`), model, serial, status (`in_stock`, `assigned`, `in_repair`, `retired`),
holder (user or none), location, purchase date, warranty end, notes, history. A ticket links to
the assets it is about.

**Knowledge article.** id (`KB-<n>`), title, body (Markdown), category, tags, status (`draft`,
`published`, `archived`), author, helpful and unhelpful counts, linked ticket count, created,
updated. Customers read published articles; agents write them. On ticket creation the system
suggests articles from the title.

**SLA policy.** One per (category, priority): first-response target and resolution target in
business minutes, business hours (weekday 08:00–18:00 in the company time zone), and an
escalation rule: at breach, notify the team lead and the assignee and raise the ticket's priority
one step. Timers pause in `pending_customer`. A (category, priority) with no policy falls back to
the same priority in any category, then to 480 and 2400 minutes.

**Notification.** recipient, kind (`ticket.assigned`, `ticket.status`, `ticket.comment`,
`ticket.mention`, `sla.breach_warning`, `sla.breached`, `asset.assigned`, `report.ready`), title,
body, ticket or asset reference, channels it went out on, read flag, created. The rule: a
notification goes to every party and watcher on the object except the actor. Per-user preferences
pick channels (`push`, `sms`, `in_app`) per kind; in_app is always on.

**Attachment.** id, owner object (ticket or comment), file name, content type, size, S3 key,
scan status (`pending`, `clean`, `blocked`), uploader, created. Upload is a presigned PUT; a
pending attachment is listed but not downloadable; the scan handler flips it.

**Audit event.** every mutation on every object: actor, action, object reference, before and
after as JSON, request id, time. Written by one consumer off the bus, read by admins.

## 4. The services in zeta

One Go module `example.com/zeta`, one cobra binary per service under `cmd/<service>`, each with
`serve`, `handle <name>`, `seed`, `get <id>` and whatever read-back commands its rows need. Every
server has its own table or tables. Ports are fixed so the Compose file and the frontends agree.

| Service | Port | Tables | Handlers | Emits | Consumes |
| --- | --- | --- | --- | --- | --- |
| `ticket` | 50051 | `tickets` (stream) | `autoclose` | `ticket.changed` via dynamostream | |
| `user` | 50052 | `users`, `teams` | | `user.changed` via dynamostream | |
| `notifications` | 50053 | `notifications`, `devices` | `dispatch` | `notification.sent` | `ticket.changed`, `sla.breached`, `sla.breach_warning`, `asset.changed`, `report.ready` |
| `asset` | 50054 | `assets` (stream) | | `asset.changed` via dynamostream | |
| `sla` | 50055 | `sla_policies`, `sla_timers` | `clock`, `escalate` | `sla.breach_warning`, `sla.breached` | `ticket.changed` |
| `knowledge` | 50056 | `articles` | `links` | | `ticket.changed` (counts linked tickets) |
| `attachment` | 50057 | `attachments`, S3 bucket `attachments` | `scan` | | S3 object-created (through the bus) |
| `audit` | 50058 | `audit_events` | `ingest` | | every `*.changed`, `sla.*`, `notification.sent` |
| `reporting` | 50059 | `reports` | `scheduler` | `report.ready` | |
| `mobile-gateway` | 50060 | none | | | |
| `dynamostream` | | none | `tickets`, `users`, `assets` | the `*.changed` events | the three table streams |

### 4.1 `ticket.v1.TicketService`

| RPC | Who | What |
| --- | --- | --- |
| `CreateTicket` | customer, agent | title, description, category, priority (customers may choose `low`/`normal`), optional `on_behalf_of` (agent only), optional asset ids, optional attachment ids. Returns the ticket. |
| `GetTicket` | party, watcher, agent | the ticket with its parties resolved to display names |
| `ListTickets` | agent | filter by status set, category, priority, assignee, team, tag, customer, created range; sort by created, updated, priority, sla due; page token |
| `ListMyTickets` | customer | the caller's tickets, open first, page token |
| `SearchTickets` | agent | free text over title, description, tags, id prefix |
| `UpdateTicket` | agent | title, description, category, priority, tags with a field mask |
| `AssignTicket` | agent | to an agent or a team or both; `open → triaged` if still open |
| `TransitionTicket` | agent | to a status, with an optional public comment; the machine in §3 rejects anything else |
| `ReopenTicket` | customer (party) | `resolved → open` inside the reopen window |
| `CancelTicket` | agent | with a reason |
| `AddComment` | party, agent | text, `internal` flag (agents only), optional attachment ids, `@login` mentions; a customer comment on `pending_customer` moves it to `in_progress` |
| `ListComments` | party, agent | internal comments filtered out for customers |
| `ListHistory` | agent | every field change |
| `AddWatcher` / `RemoveWatcher` | agent, or a user adding themself | |
| `LinkAsset` / `UnlinkAsset` | agent | checks the asset with `asset.GetAsset` |
| `LinkArticle` | agent | records the article id on the ticket |
| `GetQueueSummary` | agent | counts per status, per category, per priority, per team, oldest open age |

Store: `tickets` PK `TICKET#<id>`, SK `META` / `COMMENT#<ts>#<id>` / `HISTORY#<ts>#<n>`; GSI1
customer+updated, GSI2 status+updated, GSI3 assignee+updated, GSI4 team+updated. Stream
NEW_AND_OLD_IMAGES. Sequence counter item `COUNTER#ticket`.

### 4.2 `user.v1.UserService`

| RPC | Who | What |
| --- | --- | --- |
| `GetMe` | any | the caller, created on first call |
| `GetUser` | any | display name, role, team; email only for agents and admins |
| `ListUsers` | admin | filter by role, page token |
| `ListAgents` | agent | optionally by team |
| `SetRole` | admin | `customer`, `agent`, `admin` |
| `CreateTeam` / `UpdateTeam` / `ListTeams` / `GetTeam` | admin (read: agent) | name, lead, members |
| `SetTeamMembers` | admin | replace the member set |
| `GetPreferences` / `SetPreferences` | self | channels per notification kind, locale, time zone |

Store: `users` PK `USER#<sub>`, GSI by role, GSI by email; `teams` PK `TEAM#<id>`.

### 4.3 `notifications.v1.NotificationsService`

| RPC | Who | What |
| --- | --- | --- |
| `SendNotification` | service | internal: enqueue for a recipient set; the dispatcher applies preferences |
| `ListNotifications` | self | newest first, read and unread, page token |
| `ListUnread` | self | |
| `MarkRead` / `MarkAllRead` | self | |
| `RegisterDevice` / `UnregisterDevice` | self | platform, push token, app version |
| `StreamNotifications` | self | server streaming: delivers each new notification for the caller as it is written (long-poll on the table, 25 s keepalive) |

`dispatch` handler: reads the SQS queue bound to the kinds it consumes, decides the recipient set
(parties and watchers minus actor; team lead for SLA events; holder for asset events), writes one
row per recipient, then per preference sends an SMS through the messaging provider (`POST
{MESSAGING_API_URL}/Messages`, bearer `MESSAGING_API_TOKEN`) and a push through the push provider
(`POST {PUSH_API_URL}/send` per device token). Emits `notification.sent` with the channels used.

Store: `notifications` PK `USER#<sub>`, SK `NOTIF#<ts>#<id>`; `devices` PK `USER#<sub>`, SK
`DEVICE#<token>`.

### 4.4 `asset.v1.AssetService`

| RPC | Who | What |
| --- | --- | --- |
| `CreateAsset` / `UpdateAsset` / `RetireAsset` | agent | |
| `GetAsset` | agent, holder | |
| `ListAssets` | agent | filter by kind, status, holder, location; page token |
| `ListMyAssets` | self | assets the caller holds |
| `SearchAssets` | agent | tag, serial, model prefix |
| `AssignAsset` / `UnassignAsset` | agent | to a user; `in_stock ↔ assigned` |
| `MarkInRepair` / `MarkRepaired` | agent | with a ticket id |
| `ListAssetHistory` | agent | |

Store: `assets` PK `ASSET#<id>`, SK `META` / `HISTORY#<ts>`; GSI by holder, GSI by tag, GSI by
status. Stream on.

### 4.5 `sla.v1.SlaService`

| RPC | Who | What |
| --- | --- | --- |
| `ListPolicies` / `GetPolicy` / `UpsertPolicy` / `DeletePolicy` | admin (read: agent) | per (category, priority) |
| `GetTicketSla` | agent, party | due times, time remaining in business minutes, paused flag, breached flags |
| `ListAtRisk` | agent | tickets within N minutes of a breach, optionally by team |
| `GetAttainment` | agent | per team and per period: met, breached, average response and resolution |

`clock` handler: consumes `ticket.changed`; on create starts both timers, on first agent comment
or transition out of `open`/`triaged` stops the response timer, on `pending_customer` pauses, on
`in_progress` resumes, on `resolved`/`closed`/`cancelled` stops. Every minute it scans due timers
and emits `sla.breach_warning` at 80 % and `sla.breached` at 100 %. `escalate` handler: consumes
`sla.breached` and calls `ticket.UpdateTicket` to raise priority once, with a service token.

Store: `sla_policies` PK `POLICY#<category>#<priority>`; `sla_timers` PK `TICKET#<id>`, GSI by
due time.

### 4.6 `knowledge.v1.KnowledgeService`

| RPC | Who | What |
| --- | --- | --- |
| `CreateArticle` / `UpdateArticle` / `PublishArticle` / `ArchiveArticle` | agent | |
| `GetArticle` | any (published), agent (any) | |
| `ListArticles` | any | by category, status, tag; page token |
| `SearchArticles` | any | free text over title and body, published only for customers |
| `SuggestArticles` | any | top three for a ticket title and category |
| `RateArticle` | any | helpful or not, once per user |
| `ListArticleTickets` | agent | tickets linked to an article |

Store: `articles` PK `ARTICLE#<id>`, SK `META` / `RATING#<sub>` / `TICKET#<id>`; GSI by status,
GSI by category. Search is a scan with in-memory ranking; the table is small and the README says
so.

### 4.7 `attachment.v1.AttachmentService`

| RPC | Who | What |
| --- | --- | --- |
| `StartUpload` | party, agent | file name, content type, size; returns attachment id and a presigned PUT URL |
| `CompleteUpload` | uploader | marks uploaded, triggers the scan |
| `GetDownloadUrl` | party, agent | presigned GET; refused while scan is `pending` or `blocked` |
| `ListAttachments` | party, agent | by owner object |
| `DeleteAttachment` | uploader, agent | |

`scan` handler: consumes the S3 `Object Created` notification, which arrives on the default bus
from S3, and a synthetic copy of it that `CompleteUpload` publishes on the `ticket-desk` bus as
the fallback trigger. It reads the object's first bytes and marks `clean`, or `blocked` when the
content type is an executable or the file name ends in `.exe`, `.bat`, `.ps1`.

Store: `attachments` PK `ATTACHMENT#<id>`; GSI by owner. Bucket `attachments`, key
`<owner>/<id>/<file name>`.

### 4.8 `audit.v1.AuditService`

| RPC | Who | What |
| --- | --- | --- |
| `ListAuditEvents` | admin | by object, by actor, by action, time range; page token |
| `GetAuditEvent` | admin | |
| `ExportAuditEvents` | admin | server streaming, one event per message, for a time range |

`ingest` handler: consumes every event on the bus and writes one row per event.

Store: `audit_events` PK `OBJECT#<kind>#<id>`, SK `TS#<ts>#<id>`; GSI by actor, GSI by day.

### 4.9 `reporting.v1.ReportingService`

| RPC | Who | What |
| --- | --- | --- |
| `GetQueueReport` | agent | tickets per status, category, priority, team, over a period |
| `GetAgentWorkload` | agent | open and in-progress per agent, median age |
| `GetSlaReport` | agent | attainment per team per period, from `sla.GetAttainment` |
| `ListScheduledReports` / `CreateScheduledReport` / `DeleteScheduledReport` | admin | kind, cron, recipients |
| `RunReport` | admin | runs one now; result stored, `report.ready` emitted |

`scheduler` handler: every minute, runs due scheduled reports, stores the result row, emits
`report.ready`. Store: `reports` PK `SCHEDULE#<id>` / `RESULT#<ts>`.

### 4.10 `mobilegateway.v1.MobileGatewayService` (the phone's API)

The phone calls these over REST on the gateway's HTTP port with `Authorization: Bearer <token>`.
grpc-gateway passes the header to the gRPC server as `authorization` metadata, so the shared auth
interceptor checks it like any other call, and the gateway forwards it. An error is grpc-gateway's
JSON body (`code`, `message`, `details`) under the HTTP status grpc-gateway maps from the gRPC
code. `GET /healthz` answers `{"service":"mobile-gateway","status":"SERVING"}` once the gateway's
own gRPC health check reports serving. Responses are shaped for a screen, never for a table.
The generated OpenAPI v2 document is committed beside the generated Go code.
A write with a request body sends the whole request message as proto3 JSON (`body: "*"`):
`CreateTicket`, `AddComment`, `StartAttachmentUpload`, `RateArticle`, `ReportAssetProblem`,
`MarkRead` (`{"ids": [...]}`), `RegisterDevice` and `SetPreferences` (`{"settings": {...}}`).
`ReopenTicket`, `CompleteAttachmentUpload` and `MarkAllRead` take no body. A path variable keeps
its proto field name on the wire, such as `/v1/tickets/{ticket_id}`.

| RPC | Route | Screen | Composed from |
| --- | --- | --- | --- |
| `GetHome` | `GET /v1/home` | home | `ticket.ListMyTickets` (open), `notifications.ListUnread` count, `asset.ListMyAssets` count, `knowledge.ListArticles` (three newest) |
| `ListMyTickets` | `GET /v1/tickets` | my tickets | `ticket.ListMyTickets` with status badges and SLA due from `sla.GetTicketSla` |
| `GetTicketDetail` | `GET /v1/tickets/{ticket_id}` | ticket | `ticket.GetTicket`, `ListComments` (public), `attachment.ListAttachments`, `sla.GetTicketSla`, assignee from `user.GetUser` |
| `CreateTicket` | `POST /v1/tickets` | new ticket | `knowledge.SuggestArticles` first (returned in the response so the app can offer them), then `ticket.CreateTicket` |
| `SuggestArticles` | `GET /v1/articles:suggest` | new ticket | as the user types the title |
| `AddComment` | `POST /v1/tickets/{ticket_id}/comments` | ticket | `ticket.AddComment` |
| `ReopenTicket` | `POST /v1/tickets/{ticket_id}:reopen` | ticket | `ticket.ReopenTicket` |
| `StartAttachmentUpload` / `CompleteAttachmentUpload` | `POST /v1/attachments:start`, `POST /v1/attachments/{attachment_id}:complete` | new ticket, comment | `attachment.*`; the phone PUTs to the presigned URL itself |
| `GetAttachmentUrl` | `GET /v1/attachments/{attachment_id}/url` | ticket | `attachment.GetDownloadUrl` |
| `SearchKnowledge` / `GetArticle` / `RateArticle` | `GET /v1/articles`, `GET /v1/articles/{article_id}`, `POST /v1/articles/{article_id}:rate` | help | `knowledge.*` |
| `ListMyAssets` / `GetAsset` | `GET /v1/assets`, `GET /v1/assets/{asset_id}`, `POST /v1/assets/{asset_id}:reportProblem` | my devices | `asset.*`; `ReportAssetProblem` creates a ticket pre-linked to the asset |
| `ListNotifications` / `MarkRead` / `MarkAllRead` | `GET /v1/notifications`, `POST /v1/notifications:read`, `POST /v1/notifications:readAll` | inbox | `notifications.*` |
| `RegisterDevice` | `POST /v1/devices` | sign-in | `notifications.RegisterDevice` |
| `GetPreferences` / `SetPreferences` | `GET /v1/preferences`, `PUT /v1/preferences` | settings | `user.*` |

Path variables carry the request's own id field. The domain `notifications.StreamNotifications`
stays; the gateway relays no stream, because the phone gets new notifications by push.

### 4.11 Events

EventBridge bus `ticket-desk`. Detail type is the event name; detail is JSON. Each consumer has
its own SQS queue with a rule per detail type. Local and deployed alike.

| Event | Emitted by | Detail |
| --- | --- | --- |
| `ticket.changed` | dynamostream | `ticket_id`, `actor`, `changes: [{field, from, to}]`, `comment_id` when a comment was added, `snapshot` of the ticket |
| `user.changed` | dynamostream | `sub`, `changes` |
| `asset.changed` | dynamostream | `asset_id`, `actor`, `changes`, `snapshot` |
| `sla.breach_warning` / `sla.breached` | sla clock | `ticket_id`, `timer` (`response`/`resolution`), `due`, `team` |
| `notification.sent` | notifications dispatch | `notification_id`, `recipient`, `kind`, `channels` |
| `report.ready` | reporting scheduler | `report_id`, `kind`, `recipients` |
| S3 `Object Created` | S3 via EventBridge | the standard AWS detail |

Actor on a stream-derived event comes from the `last_actor` attribute every write sets.

### 4.12 Devtools and local stack

`docker-compose.yml`: `floci` (the local AWS emulator: DynamoDB, its streams, EventBridge, SQS, S3), `oidc-mock`
(9000), `messaging-stub` (9100: `POST /Messages`, `GET /messages`), `push-stub` (9200: `POST
/send`, `GET /sent`), `setup` (a `zeta setup` run that creates tables, streams, bucket, bus,
rules, queues with dead-letter queues and then exits), the ten gRPC servers (the gateway's REST
port 8060 is the one published to devices), the eleven
handlers (`ticket autoclose`, `dynamostream tickets|users|assets`, `notifications dispatch`,
`sla clock|escalate`, `knowledge links`, `attachment scan`, `audit ingest`, `reporting
scheduler`). `zeta seed` loads the
six users, two teams, five SLA policies, twelve assets, eight articles, fourteen tickets in every
status, with comments, a few attachments and a breached timer.

Env, per service, from `.env.example`: `AWS_ENDPOINT_URL`, `AWS_REGION`, `DYNAMO_TABLE_<name>`,
`S3_BUCKET_ATTACHMENTS`, `EVENT_BUS_NAME`, `QUEUE_URL_<consumer>`, `OIDC_ISSUER`,
`MESSAGING_API_URL`, `MESSAGING_API_TOKEN`, `PUSH_API_URL`, `PUSH_API_KEY`, `COMPANY_TZ`,
`SLA_BUSINESS_HOURS`, `TICKET_AUTOCLOSE_AFTER`, `TICKET_REOPEN_WINDOW`.

## 5. Permissions in one table

| Action | customer | agent | team lead | admin |
| --- | --- | --- | --- | --- |
| create ticket for self | yes | yes | yes | yes |
| create ticket on behalf of | | yes | yes | yes |
| read a ticket | party or watcher | yes | yes | yes |
| assign, transition, cancel, internal comment | | yes | yes | yes |
| reopen | party | | | |
| asset CRUD, link asset | | yes | yes | yes |
| write knowledge | | yes | yes | yes |
| SLA policies, teams, roles, scheduled reports | | | | yes |
| read audit | | | | yes |
| reports | | yes | yes | yes |

## 6. The web apps in gamma

Both are SvelteKit, Svelte 5 runes, TypeScript, Node adapter, one Docker image each. Sessions
through `openid-client`: the server does the code flow with PKCE, keeps access and refresh tokens
in a server-side session store (in memory locally, Redis-shaped interface), sets an HttpOnly
cookie, refreshes on expiry. Every `load` and action builds gRPC clients from
`packages/common` with the session's access token as metadata.

**customer-ui** (5173): home (open tickets, unread count, suggested reading), my tickets, new
ticket (title triggers article suggestions, attachments, pick a device from my assets), ticket
detail (public comments, attachments, SLA due, reopen), help centre (browse, search, article page,
rate), my devices (report a problem on one), inbox, settings (notification preferences).

**it-portal** (5174): queue (filters, saved views, SLA badges, at-risk strip), ticket detail
(assign, transition, cancel, internal and public comments with mentions, attachments, link asset,
link article, watchers, history), assets (list, search, detail, create, assign, repair, retire),
knowledge (list, editor with preview, publish, archive, linked tickets), reports (queue, workload,
SLA attainment), admin (users and roles, teams, SLA policies, scheduled reports, audit log).

**packages/common**: client factory (`createClients(token)` over `@connectrpc/connect-node`'s
gRPC transport), the session helpers, and the shared components (status badge, priority chip, SLA
countdown, comment thread, attachment list, article card, asset card, data table with filters,
form fields). **packages/protobuf**: `buf generate` output from `../../../zeta/proto` with
`protoc-gen-es`, committed.

## 7. The phone app in kappa

Flutter, Riverpod, go_router, the `http` package against the gateway's REST routes, and Dart
message classes generated from `zeta/proto/mobilegateway/v1` only, mapped with proto3 JSON.
Sign-in through `flutter_appauth` against the issuer. Screens mirror customer-ui: home, my
tickets, new ticket (camera or gallery attachment, suggested articles), ticket detail, help, my
devices, inbox, settings. A new notification shows a banner while the app is in the foreground:
the app refreshes the inbox on resume and every 30 seconds while open, and the README names this
as the stand-in for a platform push wiring. On the Android emulator the gateway is
`http://10.0.2.2:8060`, the issuer `10.0.2.2:9000`.
