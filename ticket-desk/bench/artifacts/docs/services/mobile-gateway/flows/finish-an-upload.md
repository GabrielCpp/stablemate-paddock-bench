---
type: flow
slug: finish-an-upload
title: Finish an upload
---
# Finish an upload

Casey's phone has sent the note to storage, after [Start an attachment](start-an-attachment.md).
It tells the gateway the upload is done, and the attachment waits for the virus scan.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Draft upload in storage](../fixtures/draft-upload.md)
- start: the five bytes of `note.txt` are in storage and the attachment is not uploaded yet
- steps:
  - [complete-attachment-upload](../http/complete-attachment-upload.md)
- end: the attachment is uploaded with the size storage holds, and waits for the scan
- verify: json_path(path="$.size", equals="5")
- verify: json_path(path="$.scanStatus", equals="pending")
