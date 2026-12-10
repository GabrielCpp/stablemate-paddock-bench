---
type: fixture
slug: completed-upload
title: Completed upload
---
# Completed upload

Casey's phone sent `note.txt` to storage and told the gateway the upload is done. The virus scan
has not judged the file yet: the local stack runs no scanner, so the file stays `pending`.

- lifetime: scenario
- provides:
  - completed_attachment_id — the id of the uploaded draft attachment
    - from: [start](#start)
    - read: completed_attachment_id
  - upload_url — the signed storage URL the bytes went to
    - from: [start](#start)
    - read: upload_url

## Steps

### start

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"file_name":"note.txt","content_type":"text/plain","size":100}' http://127.0.0.1:47080/v1/attachments:start | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps({"completed_attachment_id": d["attachment"]["id"], "upload_url": d["uploadUrl"]}))'

### send-bytes

- kind: seed
- run: printf hello | curl -fsS -X PUT -H 'Content-Type: text/plain' --data-binary @- "$upload_url" >&2

### complete

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -o /dev/null -X POST -H "Authorization: Bearer $t" "http://127.0.0.1:47080/v1/attachments/$completed_attachment_id:complete"
