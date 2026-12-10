---
type: flow
slug: report-a-device
title: Report a broken device
---
# Report a broken device

Casey's laptop goes black when the lid moves. Casey opens "My devices", taps the first one, the
laptop LT-1001, and reports a problem with it.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- start: Casey holds four devices, the laptop LT-1001 first by tag
- steps:
  - [list-my-assets](../http/list-my-assets.md)
  - [get-asset](../http/get-asset.md)
  - [report-asset-problem](../http/report-asset-problem.md)
- end: a hardware ticket named after the laptop waits for the desk
- verify: json_path(path="$.title", equals="Problem with LT-1001")
- verify: json_path(path="$.statusLabel", equals="Received")
