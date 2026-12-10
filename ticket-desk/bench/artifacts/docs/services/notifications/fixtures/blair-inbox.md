---
type: fixture
slug: blair-inbox
title: Blair inbox
---
# Blair inbox

The fixture puts two fresh unread `qa.notice` notifications in the seeded agent `blair`'s inbox
through [SendNotification](../grpc/send-notification.md), one request each, waiting after each
until the dispatcher has written it. It touches no other record.

- provides:
  - count — how many notifications the fixture sent
    - is: 2
- secrets:
  - SERVICE_TOKEN

## Steps

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient blair --kind qa.notice --title "Catch up" --count 2
- timeout: 300
