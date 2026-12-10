---
type: fixture
slug: unread-notification
title: Unread notification
---
# Unread notification

A new, unread item in Alex Agent's inbox: Dana answered on TD-4. The desk's dispatcher writes inbox
items when it tells a person about a change, and the local stack runs no dispatcher, so the step
stores the item in the inbox table the same way the dispatcher does. It is the newest item of
Alex's inbox.

- lifetime: scenario
- provides:
  - notification_id — the id of the new inbox item
    - from: [deliver](#deliver)
    - read: notification_id
  - ids — a list holding that id alone, as a mark-read request sends it
    - from: [deliver](#deliver)
    - read: ids

## Steps

### deliver

- kind: seed
- run: id="book-$(date +%s%N)"; now=$(date -u +%Y-%m-%dT%H:%M:%S.%NZ); curl -fsS -o /dev/null -X POST http://127.0.0.1:47566/ -H 'Content-Type: application/x-amz-json-1.0' -H 'X-Amz-Target: DynamoDB_20120810.PutItem' -H 'Authorization: AWS4-HMAC-SHA256 Credential=test/20260101/us-east-1/dynamodb/aws4_request, SignedHeaders=host, Signature=0' -d '{"TableName":"notifications","Item":{"pk":{"S":"USER#alex"},"sk":{"S":"NOTIF#'"$now#$id"'"},"id":{"S":"'"$id"'"},"recipient_id":{"S":"alex"},"kind":{"S":"ticket.comment"},"title":{"S":"New reply on TD-4"},"body":{"S":"Dana answered your question."},"ticket_id":{"S":"TD-4"},"channels":{"L":[{"S":"in_app"}]},"read":{"BOOL":false},"last_actor":{"S":"svc:notifications"},"created_at":{"S":"'"$now"'"}}}' && printf '{"notification_id":"%s","ids":["%s"]}' "$id" "$id"
