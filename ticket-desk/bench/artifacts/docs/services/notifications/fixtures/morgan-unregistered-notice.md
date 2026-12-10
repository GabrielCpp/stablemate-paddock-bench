---
type: fixture
slug: morgan-unregistered-notice
title: Morgan notice after unregistering
---
# Morgan notice after unregistering

The fixture registers an ios phone for the seeded agent `morgan` with
[RegisterDevice](../grpc/register-device.md), removes it again with
[UnregisterDevice](../grpc/unregister-device.md), then sends `morgan` one `report.ready`
notification through [SendNotification](../grpc/send-notification.md) and waits until the
dispatcher has written it. The user service's default preferences give an agent push for
`report.ready`, so only the removed phone decides whether push is picked. It touches no other
record.

- provides:
  - last_id — the id of the notification sent after the phone was removed
    - from: [send](#send)
- secrets:
  - SERVICE_TOKEN

## Steps

### register-and-remove

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py device --login morgan --platform ios --unregister
- timeout: 120

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient morgan --kind report.ready --title "Report ready"
- timeout: 300
