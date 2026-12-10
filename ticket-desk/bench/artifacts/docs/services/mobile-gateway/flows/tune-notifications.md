---
type: flow
slug: tune-notifications
title: Tune my notifications
---
# Tune my notifications

Morgan Lead moves to the Montreal office. Morgan opens the settings, turns push off and texts on
for ticket replies, switches to French on Montreal time, saves, and opens the settings again.

- fixture: [Signed in](../fixtures/signed-in.md) login=morgan
- fixture: [Channel choices](../fixtures/channel-choices.md)
- start: Morgan is signed in on the settings screen
- steps:
  - [get-preferences](../http/get-preferences.md)
  - [set-preferences](../http/set-preferences.md)
  - [get-preferences](../http/get-preferences.md)
- end: the settings read French on Montreal time, with replies by text and not by push
- verify: json_path(path="$.locale", equals="fr")
- verify: json_path(path="$.timeZone", equals="America/Montreal")
- verify: json_path(path="$.channels[2].push", equals=false)
- verify: json_path(path="$.channels[2].sms", equals=true)
