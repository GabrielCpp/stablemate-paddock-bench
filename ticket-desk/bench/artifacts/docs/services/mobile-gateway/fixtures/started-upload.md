---
type: fixture
slug: started-upload
title: Started upload
---
# Started upload

Casey's phone asked where to send `note.txt`, a 100-byte text file, and has not sent the file yet.
The attachment is a draft of Casey's: no ticket holds it.

- lifetime: scenario
- provides:
  - started_attachment_id — the id of the draft attachment
    - from: [start](#start)
    - read: started_attachment_id

## Steps

### start

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"file_name":"note.txt","content_type":"text/plain","size":100}' http://127.0.0.1:47080/v1/attachments:start | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps({"started_attachment_id": d["attachment"]["id"]}))'
