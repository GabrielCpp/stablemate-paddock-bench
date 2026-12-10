---
type: flow
slug: dana-home
title: Dana's home
---
# Dana's home

Dana opens the app. Dana has four open tickets, fewer than the five the home screen shows, so the
home screen lists all four, most recently updated first.

- fixture: [Signed in](../fixtures/signed-in.md) login=dana
- start: Dana has four open tickets: TD-14, TD-11, TD-4 and TD-2
- steps:
  - [get-home](../http/get-home.md)
- end: the home screen lists Dana's four open tickets, the webcam ticket TD-14 first
- verify: count(subject="$.openTickets", equals=4)
- verify: json_path(path="$.openTickets[0].id", equals="TD-14")
