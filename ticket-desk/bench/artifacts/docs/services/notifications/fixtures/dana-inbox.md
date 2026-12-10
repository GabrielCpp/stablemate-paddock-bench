---
type: fixture
slug: dana-inbox
title: Dana inbox
---
# Dana inbox

The fixture puts three fresh `qa.notice` notifications in the seeded customer `dana`'s inbox
through [SendNotification](../grpc/send-notification.md), one request each, waiting after each
until the dispatcher has written it. It then marks the newest of the three read with
[MarkRead](../grpc/mark-read.md) as `dana`. So the two older ones stay unread. It touches no other
record. No preference names the `qa.notice` kind, so the dispatcher picks in-app delivery alone.

- provides:
  - first_id — the id of the oldest notification, unread
    - from: [send](#send)
  - second_id — the id of the middle notification, unread
    - from: [send](#send)
  - last_id — the id of the newest notification, read
    - from: [send](#send)
- secrets:
  - SERVICE_TOKEN

## Steps

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient dana --kind qa.notice --title "Inbox notice" --count 3 --mark 1
- timeout: 300
