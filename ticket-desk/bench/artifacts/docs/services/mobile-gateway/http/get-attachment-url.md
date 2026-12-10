---
type: endpoint
slug: get-attachment-url
title: get-attachment-url
---
# get-attachment-url

The "Open file" link. The answer is a signed storage URL the phone downloads the file from. The URL
stays valid for 15 minutes and makes storage hand the file over as a download under its own name
and content type.

The attachment service hands out a URL only for a file whose upload is complete and which the scan
judged clean. A file the caller may not see answers 404, as if it did not exist. A caller may see a
file they uploaded, or a file of a ticket they may read.

The cases sign in as Casey. Casey's TD-1 holds the clean screenshot AT-1, Casey's TD-5 holds the
blocked `setup.exe` AT-3, and Dana's TD-4 holds AT-2.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/attachments/{attachment_id}/url
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Started upload](../fixtures/started-upload.md)
- fixture: [Completed upload](../fixtures/completed-upload.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"url": "http://127.0.0.1:47566/attachments/ticket-TD-1/AT-1/screen.png?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Expires=900&response-content-disposition=attachment%3B%20filename%3D%22screen.png%22&response-content-type=image%2Fpng&X-Amz-Signature=..."}`
- status: 200 with a signed URL to the file's place in storage
- verify: http_status(code=200, path="/v1/attachments/AT-1/url")
- verify: json_path(path="$.url", matches="^https?://[^/]+/attachments/[^?]+\\?.*X-Amz-Signature=.+$")
- errors: 400 when the upload is not complete
- verify: http_status(code=400, path="/v1/attachments/@started-upload.started_attachment_id/url")
- verify: json_path(path="$.message", matches="^the upload of AT-[0-9]+ is not complete$")
- errors: 400 when the scan has not judged the file yet
- verify: http_status(code=400, path="/v1/attachments/@completed-upload.completed_attachment_id/url")
- verify: json_path(path="$.message", equals="note.txt is still being scanned")
- errors: 403 when the scan blocked the file
- verify: http_status(code=403, path="/v1/attachments/AT-3/url")
- verify: json_path(path="$.message", equals="setup.exe was blocked by the scan")
- errors: 404 when the file belongs to another customer's ticket
- verify: http_status(code=404, path="/v1/attachments/AT-2/url")
- verify: json_path(path="$.message", equals="attachment AT-2 not found")
- auth: a signed-in caller who may see the file
- verify: http_status(code=401, path="/v1/attachments/AT-1/url")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.GetAttachmentUrl` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.GetAttachmentUrl` @95099c714128

## Invocations

### open-screenshot

- on: [get-attachment-url](get-attachment-url.md)
- trigger: Casey taps the screenshot on TD-1
- does: answers 200 with a URL to the screenshot that asks storage to hand it over as a download under its own name
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/attachments/AT-1/url")
- verify: json_path(path="$.url", matches="^https?://[^/]+/attachments/ticket-TD-1/AT-1/screen\\.png\\?.+$")
- verify: json_path(path="$.url", matches="response-content-disposition=attachment%3B%20filename%3D%22screen\\.png%22")
