---
type: endpoint
slug: set-preferences
title: set-preferences
---
# set-preferences

Saving the notification settings screen. The phone sends the choices the caller changed, and may
send a new language and time zone. The answer is the whole settings screen as it now stands, in the
layout [get-preferences](get-preferences.md) describes.

The user service applies each choice to its kind and keeps every kind the phone did not send as
it was. It keeps the in-app message on whatever the phone sends. A language or a time zone sent
empty keeps the one stored. A kind the desk does not have refuses the whole request with 400.

The cases sign in as Morgan Lead, an agent. Only this page and
[Tune my notifications](../flows/tune-notifications.md) change Morgan's settings, and both save the
same choices.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: PUT
- path: /v1/preferences
- fixture: [Signed in](../fixtures/signed-in.md) login=morgan
- fixture: [Channel choices](../fixtures/channel-choices.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"channels": [{"kind": "ticket.assigned", "push": true, "sms": false, "inApp": true}, {"kind": "ticket.status", "push": true, "sms": false, "inApp": true}, {"kind": "ticket.comment", "push": false, "sms": true, "inApp": true}], "locale": "fr", "timeZone": "America/Montreal"}`
- status: 200 with the settings in French on Montreal time, replies by text and not by push, the in-app message still on and the other kinds as they were
- arrange: body(field="settings.channels", value="@channel-choices.quiet_replies")
- arrange: body(field="settings.locale", value="fr")
- arrange: body(field="settings.timeZone", value="America/Montreal")
- verify: http_status(code=200, path="/v1/preferences")
- verify: json_path(path="$.locale", equals="fr")
- verify: json_path(path="$.timeZone", equals="America/Montreal")
- verify: json_path(path="$.channels[2].kind", equals="ticket.comment")
- verify: json_path(path="$.channels[2].push", equals=false)
- verify: json_path(path="$.channels[2].sms", equals=true)
- verify: json_path(path="$.channels[2].inApp", equals=true)
- verify: json_path(path="$.channels[0].push", equals=true)
- verify: json_path(path="$.channels[0].sms", equals=false)
- errors: 400 when a choice names a kind the desk does not have
- arrange: body(field="settings.channels", value="@channel-choices.unknown_kind")
- verify: http_status(code=400, path="/v1/preferences")
- verify: json_path(path="$.message", equals="unknown notification kind")
- auth: a signed-in person, not a service
- arrange: body(field="settings.locale", value="fr")
- verify: http_status(code=401, path="/v1/preferences")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.SetPreferences` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.SetPreferences` @04e3f5cec4c4
- moves: to [French preferences](mobile-gateway.md#french-preferences)

## Invocations

### empty-language

- on: [set-preferences](set-preferences.md)
- trigger: Morgan saves the screen with the language and the time zone left empty
- does: answers 200 and keeps the stored language and time zone
- fixture: [Signed in](../fixtures/signed-in.md) login=morgan
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="settings.locale", value="")
- arrange: body(field="settings.timeZone", value="")
- verify: http_status(code=200, path="/v1/preferences")
- verify: json_path(path="$.locale", equals="fr")
- verify: json_path(path="$.timeZone", equals="America/Montreal")
- moves: none, because an empty language and an empty time zone keep the stored ones
