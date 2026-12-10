---
type: flow
slug: ada-home
title: Ada's home
---
# Ada's home

Ada Admin reported five flickering desk lamps from the phone, one ticket each. Ada opens the app:
exactly five open tickets, which is as many as the home screen shows.

- fixture: [Signed in](../fixtures/signed-in.md) login=admin
- fixture: [Five open tickets](../fixtures/five-open-tickets.md)
- start: Ada has exactly five open tickets
- steps:
  - [get-home](../http/get-home.md)
- end: the home screen lists all five
- verify: count(subject="$.openTickets", equals=5)
- verify: json_path(path="$.displayName", equals="Ada Admin")
