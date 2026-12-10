---
type: fixture
slug: crowded-inbox
title: Crowded inbox
---
# Crowded inbox

The fixture puts 101 fresh `qa.page` notifications in the seeded agent `alex`'s inbox through
[SendNotification](../grpc/send-notification.md), one request each, then lists `alex`'s inbox
until the dispatcher has written all of them. So the inbox holds more entries than the largest
page. It touches no other record.

- provides:
  - count — how many notifications the fixture sent
    - is: 101
- secrets:
  - SERVICE_TOKEN

## Steps

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient alex --kind qa.page --title "Page filler" --count 101 --batch
- timeout: 600
