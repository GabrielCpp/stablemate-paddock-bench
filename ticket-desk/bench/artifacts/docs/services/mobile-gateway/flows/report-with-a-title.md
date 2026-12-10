---
type: flow
slug: report-with-a-title
title: Report with a title
---
# Report with a title

Casey opens "My devices", picks the first device and reports a problem, this time with a title of
Casey's own.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- start: Casey holds four devices
- steps:
  - [list-my-assets](../http/list-my-assets.md)
  - [given-title](../http/report-asset-problem.md#given-title)
- end: the new ticket carries the title Casey wrote
- verify: json_path(path="$.title", equals="Monitor flickers")
- verify: json_path(path="$.category", equals="hardware")
