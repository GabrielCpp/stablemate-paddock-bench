---
type: flow
slug: clear-my-inbox
title: Clear my inbox
---
# Clear my inbox

Alex Agent opens the inbox, reads Dana's new reply, then marks everything else read and looks at
the inbox again.

- fixture: [Signed in](../fixtures/signed-in.md) login=alex
- fixture: [Unread notification](../fixtures/unread-notification.md)
- start: Alex's newest message is an unread reply on TD-4
- steps:
  - [list-notifications](../http/list-notifications.md)
  - [mark-read](../http/mark-read.md)
  - [mark-all-read](../http/mark-all-read.md)
  - [list-notifications](../http/list-notifications.md)
- end: no message of Alex's inbox is unread
- verify: json_path(path="$.unreadCount", equals=0)
- verify: json_path(path="$.items[0].read", equals=true)
