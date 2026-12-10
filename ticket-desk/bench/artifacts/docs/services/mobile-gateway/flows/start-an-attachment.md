---
type: flow
slug: start-an-attachment
title: Start an attachment
---
# Start an attachment

Casey picks a note on the phone to attach to the ticket being written. The phone asks the gateway
where to send it, and gets a draft attachment and a storage URL. The phone then sends the bytes to
storage itself, which is not a gateway route, and [Finish an upload](finish-an-upload.md) goes on
from there.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- start: Casey is signed in and writing a ticket
- steps:
  - [start-attachment-upload](../http/start-attachment-upload.md)
- end: Casey's phone holds a storage URL for a draft of Casey's that nobody can download yet
- verify: json_path(path="$.uploadUrl", matches="^https?://[^/]+/attachments/draft-casey/AT-[0-9]+/note\\.txt\\?.+$")
- verify: json_path(path="$.attachment.downloadable", equals=false)
