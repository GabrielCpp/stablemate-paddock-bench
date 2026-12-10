---
type: flow
slug: follow-my-tickets
title: Follow my tickets
---
# Follow my tickets

Casey opens the app to check on the laptop ticket. Casey sees the home screen, goes to "My
tickets", opens TD-1 and opens the screenshot attached to it.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Seeded ticket](../fixtures/seeded-ticket.md) id=TD-1
- fixture: [Seeded attachment](../fixtures/seeded-attachment.md) id=AT-1
- start: Casey is signed in, and Casey's ticket TD-1 holds the clean screenshot AT-1
- steps:
  - [get-home](../http/get-home.md)
  - [list-my-tickets](../http/list-my-tickets.md)
  - [get-ticket-detail](../http/get-ticket-detail.md)
  - [get-attachment-url](../http/get-attachment-url.md)
- end: Casey holds a signed link that downloads the screenshot
- verify: json_path(path="$.url", matches="^https?://[^/]+/attachments/ticket-TD-1/AT-1/screen\\.png\\?.+$")
