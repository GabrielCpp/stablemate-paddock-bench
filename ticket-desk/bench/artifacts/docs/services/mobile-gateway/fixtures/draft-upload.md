---
type: fixture
slug: draft-upload
title: Draft upload in storage
---
# Draft upload in storage

Casey's phone asked where to send `note.txt`, announced as 100 bytes, then sent the five bytes
`hello` straight to the storage URL it got back. The phone has not told the gateway the upload is
done yet. The attachment is a draft of Casey's: no ticket holds it.

- lifetime: scenario
- provides:
  - attachment_id — the id of the draft attachment
    - from: [start](#start)
    - read: attachment_id
  - upload_url — the signed storage URL the bytes went to
    - from: [start](#start)
    - read: upload_url

## Steps

### start

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"file_name":"note.txt","content_type":"text/plain","size":100}' http://127.0.0.1:47080/v1/attachments:start | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps({"attachment_id": d["attachment"]["id"], "upload_url": d["uploadUrl"]}))'

### send-bytes

- kind: seed
- run: printf hello | curl -fsS -X PUT -H 'Content-Type: text/plain' --data-binary @- "$upload_url" >&2
