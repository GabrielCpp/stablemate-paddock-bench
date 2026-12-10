---
type: flow
slug: mark-everything-read
title: Mark everything read
---
# Mark everything read

Dana answered on TD-4, and Alex Agent has not opened the message. Alex taps "Mark all as read"
without opening the inbox.

- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- start: Alex's inbox holds at least one unread message
- steps:
  - [mark-all-read](../http/mark-all-read.md)
- end: the answer counts at least one message marked read
- verify: json_path(path="$.marked", matches="^[1-9][0-9]*$")
