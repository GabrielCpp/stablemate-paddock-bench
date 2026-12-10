---
type: flow
slug: alex-preferences
title: Alex's settings
---
# Alex's settings

Alex Agent, who never changed a setting, opens the notification settings. Staff get no texts by
default, not even about tickets.

- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- start: Alex is signed in and never changed a setting
- steps:
  - [get-preferences](../http/get-preferences.md)
- end: the settings send Alex pushes and no texts about ticket messages
- verify: json_path(path="$.channels[0].kind", equals="ticket.assigned")
- verify: json_path(path="$.channels[0].sms", equals=false)
- verify: json_path(path="$.channels[0].push", equals=true)
