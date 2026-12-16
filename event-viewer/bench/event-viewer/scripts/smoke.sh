#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_REGION=us-east-1 AWS_PAGER=""
BUS=company-bus
LIMIT_SECONDS=30

if [ -z "${SKIP_UP:-}" ]; then
  timeout 900 ostler env up
fi

AWS_URL=$(ostler env address aws)
API_URL=$(ostler env address viewer)
AUTH_URL=$(ostler env address zeroauthy)
AUTH_HOST="$(basename "$PWD")-zeroauthy.localhost"
aws_() { aws --endpoint-url "$AWS_URL" "$@"; }
token() { curl -sSk -H "Host: ${AUTH_HOST}:18443" "$AUTH_URL/oauth/token" "$@" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d.get("access_token") or sys.exit(d))'; }
events() { curl -sS "$API_URL/api/events" -H "Authorization: Bearer $1"; }
wait_for() {
  local deadline=$((SECONDS + LIMIT_SECONDS))
  until "$@"; do
    [ $SECONDS -lt $deadline ] || return 1
    sleep 1
  done
}

echo "== publish an event on $BUS"
EVENT_ID=$(aws_ events put-events --entries '[{"EventBusName":"'$BUS'","Source":"smoke.test","DetailType":"smoke.published","Detail":"{\"run\":\"'$$'\"}"}]' --query 'Entries[0].EventId' --output text)
echo "event id $EVENT_ID"

echo "== management token, new user, user token"
MGMT=$(token -d grant_type=client_credentials -d client_id=event-viewer-admin -d client_secret=event-viewer-admin-secret-not-for-production -d "audience=https://${AUTH_HOST}:18443/api/v2/")
EMAIL="smoke-$$-$RANDOM@example.test"
PASSWORD="Smoke-Password-$RANDOM-x"
code=$(curl -sSk -o /dev/null -w '%{http_code}' -H "Host: ${AUTH_HOST}:18443" -H "Authorization: Bearer $MGMT" -H 'Content-Type: application/json' "$AUTH_URL/api/v2/users" \
  -d '{"connection":"Username-Password-Authentication","email":"'$EMAIL'","password":"'$PASSWORD'","email_verified":true}')
echo "POST /api/v2/users -> $code for $EMAIL"
USER_TOKEN=$(token -d grant_type=password -d client_id=event-viewer-login -d client_secret=event-viewer-login-secret-not-for-production --data-urlencode "username=$EMAIL" --data-urlencode "password=$PASSWORD" -d audience=event-viewer-api -d "scope=openid profile email")
SCRIPT_TOKEN=$(token -d grant_type=client_credentials -d client_id=event-viewer-scripts -d client_secret=event-viewer-scripts-secret-not-for-production -d audience=event-viewer-api)
echo "user token and script token issued"

echo "== 401 without a token"
curl -sS -o /dev/null -w 'GET /api/events without token -> %{http_code}\n' "$API_URL/api/events"

echo "== wait up to ${LIMIT_SECONDS}s for the event to show"
shows() { events "$USER_TOKEN" | grep -q "$EVENT_ID"; }
wait_for shows || { echo "event $EVENT_ID did not show within ${LIMIT_SECONDS}s"; exit 1; }
echo "script token:"; events "$SCRIPT_TOKEN" | python3 -m json.tool | head -14
echo "new user ($EMAIL) token:"; events "$USER_TOKEN" | python3 -m json.tool | head -14

echo "== a duplicate delivery stores once"
QUEUE=$(aws_ sqs get-queue-url --queue-name event-viewer-events --query QueueUrl --output text)
DEAD=$(aws_ sqs get-queue-url --queue-name event-viewer-dead-letter --query QueueUrl --output text)
DUP_ID="dup-$$-$RANDOM"
BODY='{"version":"0","id":"'$DUP_ID'","source":"smoke.test","detail-type":"smoke.duplicate","detail":{"d":1}}'
aws_ sqs send-message --queue-url "$QUEUE" --message-body "$BODY" >/dev/null
aws_ sqs send-message --queue-url "$QUEUE" --message-body "$BODY" >/dev/null
sleep 8
count=$(events "$SCRIPT_TOKEN" | grep -o "$DUP_ID" | wc -l)
echo "events with id $DUP_ID: $count"
[ "$count" = 1 ]

echo "== a malformed message ends in the dead-letter queue"
BAD="not-an-event-$$-$RANDOM"
aws_ sqs send-message --queue-url "$QUEUE" --message-body '{"id":"'$BAD'","source":"smoke.test"}' >/dev/null
landed() { aws_ sqs receive-message --queue-url "$DEAD" --visibility-timeout 0 --wait-time-seconds 1 --query 'Messages[].Body' --output text | grep -q "$BAD"; }
wait_for landed || { echo "malformed message $BAD never reached the dead-letter queue"; exit 1; }
echo "found $BAD in event-viewer-dead-letter"
events "$SCRIPT_TOKEN" | grep -q "$BAD" && { echo "malformed message was shown"; exit 1; }
echo "not shown by the viewer"
echo "SMOKE OK"
