---
type: fixture
slug: admin-inbox
title: Admin inbox
---
# Admin inbox

The fixture puts two fresh `report.ready` notifications in the seeded `admin` person's inbox
through the service itself. It calls [SendNotification](../grpc/send-notification.md) with the
service token once per notification, each with `admin` alone and a title no earlier run used.
After each call it lists `admin`'s inbox until the notification the dispatcher writes for that
event is there, so the second is strictly newer than the first. It touches no other record.
`admin` has no registered phone.

The fixture knows each id before it lands: it is the first 32 hex digits of the SHA-256 of
`<event id>|admin`, as [the notification](../concepts/notification.md) explains.

- provides:
  - first_id — the id of the older notification
    - from: [send](#send)
  - last_id — the id of the newer notification
    - from: [send](#send)
  - last_title — the title of the newer notification
    - from: [send](#send)
- secrets:
  - SERVICE_TOKEN

## Steps

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient admin --kind report.ready --title "Report ready" --count 2
- timeout: 300
