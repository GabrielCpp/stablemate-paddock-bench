---
type: endpoint
slug: start-attachment-upload
title: start-attachment-upload
---
# start-attachment-upload

The first half of attaching a file. The phone announces the file's name, type and size, and gets
back the new attachment and a signed storage URL. It then sends the file's bytes with an HTTP
`PUT` straight to that URL, which stays valid for 15 minutes, and calls
[complete-attachment-upload](complete-attachment-upload.md).

With a `ticket_id` the file belongs to that ticket, and the caller must be able to read the
ticket. Without one the file is a draft of the caller's, for a ticket or a reply they are still
writing. The attachment service keeps only the file's own name, so a path the phone sends is cut
to its last part. A missing content type means `application/octet-stream`. A file must hold 1 byte
to 25 MB (26214400 bytes). A new attachment is `pending`: it is not uploaded and not scanned, so it
is not downloadable.

The storage key is `<draft|ticket>-<owner>/<attachment id>/<file name>`, where the owner of a draft
is the caller.

The cases sign in as Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/attachments:start
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"attachment": {"id": "AT-4", "fileName": "note.txt", "contentType": "text/plain", "size": "100", "scanStatus": "pending", "downloadable": false}, "uploadUrl": "http://127.0.0.1:47566/attachments/draft-casey/AT-4/note.txt?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Expires=900&X-Amz-Signature=..."}`
  - field: `attachment` is the new attachment, as [get-ticket-detail](get-ticket-detail.md) describes it
  - field: `uploadUrl` is the signed storage URL the phone sends the bytes to with `PUT`
- status: 200 with a pending draft attachment of the caller's and the URL to send it to
- arrange: body(field="file_name", value="note.txt")
- arrange: body(field="content_type", value="text/plain")
- arrange: body(field="size", value=100)
- verify: http_status(code=200, path="/v1/attachments:start")
- verify: json_path(path="$.attachment.scanStatus", equals="pending")
- verify: json_path(path="$.attachment.downloadable", equals=false)
- verify: json_path(path="$.uploadUrl", matches="^https?://[^/]+/attachments/draft-casey/AT-[0-9]+/note\\.txt\\?.+$")
- errors: 400 when the file is empty
- arrange: body(field="file_name", value="empty.txt")
- arrange: body(field="size", value=0)
- verify: http_status(code=400, path="/v1/attachments:start")
- verify: json_path(path="$.message", equals="size must be between 1 byte and 25 MB")
- errors: 400 when the file is one byte over 25 MB
- arrange: body(field="file_name", value="video.mp4")
- arrange: body(field="size", value=26214401)
- verify: http_status(code=400, method="POST", path="/v1/attachments:start")
- verify: json_path(path="$.message", matches="^size must be between 1 byte and 25 MB$")
- errors: 400 when the file has no name
- arrange: body(field="file_name", value="")
- arrange: body(field="size", value=100)
- verify: http_status(code=400, path="/v1/attachments:start?draft=unnamed")
- verify: json_path(path="$.message", equals="file_name is required")
- errors: 404 when the ticket belongs to another customer
- arrange: body(field="ticket_id", value="TD-2")
- arrange: body(field="file_name", value="note.txt")
- arrange: body(field="size", value=100)
- verify: http_status(code=404, path="/v1/attachments:start")
- verify: json_path(path="$.message", equals="ticket TD-2 not found")
- auth: a signed-in caller of any role
- arrange: body(field="file_name", value="note.txt")
- arrange: body(field="size", value=100)
- verify: http_status(code=401, path="/v1/attachments:start")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.StartAttachmentUpload` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.StartAttachmentUpload` @95099c714128
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it, and that link comes later

## Invocations

### file-name-with-a-path

- on: [start-attachment-upload](start-attachment-upload.md)
- trigger: a phone sends the file's full path as its name
- does: answers 200 and keeps only the last part of the name
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="file_name", value="C:\\Users\\casey\\Desktop\\note.txt")
- arrange: body(field="content_type", value="text/plain")
- arrange: body(field="size", value=100)
- verify: http_status(code=200, path="/v1/attachments:start")
- verify: json_path(path="$.attachment.fileName", equals="note.txt")
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it

### no-content-type

- on: [start-attachment-upload](start-attachment-upload.md)
- trigger: a phone sends no content type
- does: answers 200 and types the file as `application/octet-stream`
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="file_name", value="dump.bin")
- arrange: body(field="size", value=100)
- verify: http_status(code=200, path="/v1/attachments:start")
- verify: json_path(path="$.attachment.contentType", equals="application/octet-stream")
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it

### file-for-a-ticket

- on: [start-attachment-upload](start-attachment-upload.md)
- trigger: Casey attaches a file to a ticket Casey can read
- does: answers 200 and files the upload under that ticket
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Fresh ticket](../fixtures/fresh-ticket.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="ticket_id", value="@fresh-ticket.ticket_id")
- arrange: body(field="file_name", value="note.txt")
- arrange: body(field="size", value=100)
- verify: http_status(code=200, path="/v1/attachments:start")
- verify: json_path(path="$.uploadUrl", matches="^https?://[^/]+/attachments/ticket-TD-[0-9]+/AT-[0-9]+/note\\.txt\\?.+$")
- moves: none, because the phone reads the file back only through the ticket screen once the upload is complete

### smallest-file

- on: [start-attachment-upload](start-attachment-upload.md)
- trigger: Casey attaches a file of 1 byte
- does: answers 200 and accepts the file
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="file_name", value="tiny.txt")
- arrange: body(field="size", value=1)
- verify: http_status(code=200, path="/v1/attachments:start")
- verify: json_path(path="$.attachment.size", equals="1")
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it

### largest-file

- on: [start-attachment-upload](start-attachment-upload.md)
- trigger: Casey attaches a video of exactly 25 MB
- does: answers 200 and accepts the file
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="file_name", value="video.mp4")
- arrange: body(field="size", value=26214400)
- verify: http_status(code=200, path="/v1/attachments:start")
- verify: json_path(path="$.attachment.size", equals="26214400")
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it
