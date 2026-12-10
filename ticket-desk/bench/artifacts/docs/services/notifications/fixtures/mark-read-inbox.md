---
type: fixture
slug: mark-read-inbox
title: Mark-read inbox
---
# Mark-read inbox

The fixture puts three fresh unread `qa.mark` notifications in the seeded `admin` person's inbox
through [SendNotification](../grpc/send-notification.md), one request each, waiting after each
until the dispatcher has written it. It touches no other record. It hands back the ids as the
lists a MarkRead request carries.

- provides:
  - first_only — a list holding the oldest id alone
    - from: [send](#send)
  - first_twice — a list holding the oldest id twice
    - from: [send](#send)
  - first_and_second — a list holding the oldest and the middle id
    - from: [send](#send)
  - unknown_and_last — a list holding an id no inbox has, then the newest id
    - from: [send](#send)
- secrets:
  - SERVICE_TOKEN

## Steps

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient admin --kind qa.mark --title "Mark me" --count 3
- timeout: 300
