---
type: fixture
slug: sent-notification
title: Notification sent while streaming
---
# Notification sent while streaming

The fixture sends one `qa.live` notification to both `admin` and `casey`, five seconds after it
starts, in one [SendNotification](../grpc/send-notification.md) request with the service token.
It starts the send in the background and returns at once, so a stream the claim opens is already
listening when the dispatcher writes the two notifications. The title starts with `Live notice`.
It touches no other record.

A stream claim cannot make this call with `while_open`. That call carries the stream's own
metadata, and no single token both opens a stream, which needs a person, and sends a
notification, which needs a service.

- provides:
  - kind — the kind of the notification it sends
    - is: qa.live
- secrets:
  - SERVICE_TOKEN
- lifetime: scenario

## Steps

### send-later

- kind: serve
- run: python3 docs/services/notifications/ops/qa_notify.py send --recipient admin --also casey --kind qa.live --title "Live notice" --delay 5 --no-wait
