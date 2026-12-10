---
type: endpoint
slug: get-preferences
title: get-preferences
---
# get-preferences

The notification settings screen: for each kind of message the desk sends, whether the caller
gets a push, a text and an in-app message, plus the language and the time zone the desk writes to
them in.

The list always holds the eight kinds in this order: `ticket.assigned`, `ticket.status`,
`ticket.comment`, `ticket.mention`, `sla.breach_warning`, `sla.breached`, `asset.assigned`,
`report.ready`. A kind the caller never changed keeps the desk's default: push on, in-app on, and a
text only for a customer and only for the four `ticket.` kinds. The in-app message is always on. A
caller who never chose reads `en` and `Europe/Paris`.

The cases sign in as Dana, a customer who never changed a setting.
[Alex's settings](../flows/alex-preferences.md) shows the defaults of an agent.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/preferences
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- does: lists the eight kinds in a fixed order
- verify: json_path(path="$.channels[0].kind", equals="ticket.assigned")
- verify: json_path(path="$.channels[4].kind", equals="sla.breach_warning")
- verify: json_path(path="$.channels[7].kind", equals="report.ready")
- does: keeps the in-app message on for every kind
- verify: json_path(path="$.channels[2].inApp", equals=true)
- response:
  - media: `application/json`
  - body: `{"channels": [{"kind": "ticket.assigned", "push": true, "sms": true, "inApp": true}], "locale": "en", "timeZone": "Europe/Paris"}`
  - field: `channels` holds one choice per kind, each with `kind`, `push`, `sms` and `inApp`
- status: 200 with the caller's eight channel choices
- verify: http_status(code=200, path="/v1/preferences")
- verify: count(subject="$.channels", equals=8)
- auth: a signed-in person, not a service
- verify: http_status(code=401, path="/v1/preferences")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.GetPreferences` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.GetPreferences` @04e3f5cec4c4
- code: `repo://zeta/mobile-gateway/service/more.go::settings` @04e3f5cec4c4

## Invocations

### customer-defaults

- on: [get-preferences](get-preferences.md)
- trigger: Dana opens the settings for the first time
- does: answers 200 with English, Paris time, and texts about ticket messages only
- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/preferences")
- verify: json_path(path="$.locale", equals="en")
- verify: json_path(path="$.timeZone", equals="Europe/Paris")
- verify: json_path(path="$.channels[3].sms", equals=true)
- verify: json_path(path="$.channels[4].sms", equals=false)
- verify: json_path(path="$.channels[4].push", equals=true)
