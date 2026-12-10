---
type: flow
slug: alex-home-badge
title: Alex's inbox badge
---
# Alex's inbox badge

Dana answered on TD-4, and the desk told Alex Agent. Alex opens the app: the home screen counts
the unread message on the inbox badge.

- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- start: Alex's inbox holds an unread message
- steps:
  - [get-home](../http/get-home.md)
- end: the home screen counts at least one unread message
- verify: json_path(path="$.unreadCount", matches="^[1-9][0-9]*$")
