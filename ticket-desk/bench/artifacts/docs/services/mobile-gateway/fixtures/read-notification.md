---
type: fixture
slug: read-notification
title: Read notification
---
# Read notification

An item of Alex Agent's inbox that Alex has already read: TD-11 changed status. The step stores it
in the inbox table the way the desk's dispatcher does, already marked read. It is the newest item
of Alex's inbox.

- lifetime: scenario
- provides:
  - notification_id — the id of the read inbox item
    - from: [deliver](#deliver)
    - read: notification_id
  - ids — a list holding that id alone, as a mark-read request sends it
    - from: [deliver](#deliver)
    - read: ids

## Steps

### deliver

- kind: seed
- run: id="book-$(date +%s%N)"; now=$(date -u +%Y-%m-%dT%H:%M:%S.%NZ); curl -fsS -o /dev/null -X POST http://127.0.0.1:47566/ -H 'Content-Type: application/x-amz-json-1.0' -H 'X-Amz-Target: DynamoDB_20120810.PutItem' -H 'Authorization: AWS4-HMAC-SHA256 Credential=test/20260101/us-east-1/dynamodb/aws4_request, SignedHeaders=host, Signature=0' -d '{"TableName":"notifications","Item":{"pk":{"S":"USER#alex"},"sk":{"S":"NOTIF#'"$now#$id"'"},"id":{"S":"'"$id"'"},"recipient_id":{"S":"alex"},"kind":{"S":"ticket.status"},"title":{"S":"TD-11 is being looked at"},"body":{"S":"Morgan Lead triaged the ticket."},"ticket_id":{"S":"TD-11"},"channels":{"L":[{"S":"in_app"}]},"read":{"BOOL":true},"last_actor":{"S":"svc:notifications"},"created_at":{"S":"'"$now"'"}}}' && printf '{"notification_id":"%s","ids":["%s"]}' "$id" "$id"
