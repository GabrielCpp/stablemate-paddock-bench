---
type: fixture
slug: casey-ticket-notice
title: Casey ticket notice
---
# Casey ticket notice

The fixture puts one fresh `ticket.comment` notification in the seeded customer `casey`'s inbox
through [SendNotification](../grpc/send-notification.md), with the service token, and waits until
the dispatcher has written it. `casey` has the phone number `+15550100001` and the android phone
the seed registers, push token `device-token-casey-1`. The user service's default preferences
give a customer push and SMS for every `ticket.` kind. It touches no other record.

Its last step reads what the stack's provider stubs received, and fails unless both deliveries
went out. The messaging stub lists each SMS at `GET /messages` and the push stub each push at
`GET /sent`.

- provides:
  - last_id — the id of the notification
    - from: [send](#send)
  - last_title — the title of the notification
    - from: [send](#send)
- secrets:
  - SERVICE_TOKEN

## Steps

### send

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient casey --kind ticket.comment --title "New comment" --body "QA comment" --ticket TD-1
- timeout: 300

### providers-received

The step passes once the messaging stub holds an SMS to `+15550100001` whose text is
`<title>: QA comment`, and the push stub holds a push to `device-token-casey-1` on `android`
with the title, the body and a `data` map whose `notification_id` is the notification's id and
whose `kind` is `ticket.comment`.

- kind: verify
- run: python3 docs/services/notifications/ops/qa_notify.py providers --id "$last_id" --title "$last_title" --body "QA comment" --kind ticket.comment --phone +15550100001 --push-token device-token-casey-1 --platform android
- timeout: 120
