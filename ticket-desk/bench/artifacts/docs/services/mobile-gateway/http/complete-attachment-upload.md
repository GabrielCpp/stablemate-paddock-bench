---
type: endpoint
slug: complete-attachment-upload
title: complete-attachment-upload
---
# complete-attachment-upload

The second half of attaching a file. Once the phone has sent the bytes to the URL
[start-attachment-upload](start-attachment-upload.md) gave it, it says so here. The attachment
service checks the file is in storage, records the size storage holds, marks the attachment
uploaded and asks the virus scan to judge it. The answer is the attachment, still `pending` until
the scan's verdict lands. The route reads no body.

Only the person who started the upload, or an agent, may complete it. A file the caller may not see
answers 404, as if it did not exist.

The cases sign in as Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/attachments/{attachment_id}:complete
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Draft upload in storage](../fixtures/draft-upload.md)
- fixture: [Started upload](../fixtures/started-upload.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "AT-5", "fileName": "note.txt", "contentType": "text/plain", "size": "5", "scanStatus": "pending", "downloadable": false}`
  - field: the body is the attachment, as [get-ticket-detail](get-ticket-detail.md) describes it
- status: 200 with the uploaded attachment, waiting for the scan and not yet downloadable
- arrange: no_body()
- verify: http_status(code=200, method="POST", path="/v1/attachments/@draft-upload.attachment_id:complete")
- verify: json_path(path="$.scanStatus", equals="pending")
- verify: json_path(path="$.downloadable", equals=false)
- errors: 400 when no file reached the storage URL yet
- arrange: no_body()
- verify: http_status(code=400, path="/v1/attachments/@started-upload.started_attachment_id:complete")
- verify: json_path(path="$.message", equals="no file has been uploaded to the URL yet")
- errors: 404 when the file belongs to another customer's ticket
- arrange: no_body()
- verify: http_status(code=404, path="/v1/attachments/AT-2:complete")
- verify: json_path(path="$.message", equals="attachment AT-2 not found")
- auth: a signed-in caller who started the upload, or an agent
- arrange: no_body()
- verify: http_status(code=401, path="/v1/attachments/AT-2:complete")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.CompleteAttachmentUpload` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.CompleteAttachmentUpload` @95099c714128
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it, and that link comes later

## Invocations

### size-from-storage

The phone announced `note.txt` as 100 bytes and sent the five bytes `hello`.

- on: [complete-attachment-upload](complete-attachment-upload.md)
- trigger: Casey's phone finishes sending a file that is smaller than it announced
- does: answers 200 and records the size of the file storage holds, not the size the phone announced
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Draft upload in storage](../fixtures/draft-upload.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: no_body()
- verify: http_status(code=200, path="/v1/attachments/@draft-upload.attachment_id:complete")
- verify: json_path(path="$.size", equals="5")
- moves: none, because the phone reads an attachment back only through the ticket or the reply that links it
