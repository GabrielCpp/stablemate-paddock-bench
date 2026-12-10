---
type: endpoint
slug: list-my-assets
title: list-my-assets
---
# list-my-assets

The "My devices" screen: every device the company lent the caller, sorted by asset tag. Each device
is a card with its tag, kind, model, status, location and warranty end. The list has no pages.

The cases sign in as Casey, who holds the laptops LT-1001 and LT-1005, the monitor MN-2001 and the
dock PR-4001. LT-1005 is at the repair bench.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/assets
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"assets": [{"id": "AS-1", "tag": "LT-1001", "kind": "laptop", "model": "ThinkBook 14", "status": "assigned", "location": "Paris HQ, desk 4B", "warrantyEnd": "2026-11-24T10:00:00Z"}]}`
  - field: `assets` holds device cards, as [get-asset](get-asset.md) describes them
- status: 200 with the caller's devices
- verify: http_status(code=200, path="/v1/assets")
- verify: json_path(path="$.assets[0].id", matches="^AS-[0-9]+$")
- capture: asset_id from $.assets[0].id
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/assets")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.ListMyAssets` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.ListMyAssets` @04e3f5cec4c4

## Invocations

### caseys-devices

- on: [list-my-assets](list-my-assets.md)
- trigger: Casey opens "My devices"
- does: answers 200 with the four devices Casey holds, sorted by tag
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/assets")
- verify: count(subject="$.assets", equals=4)
- verify: json_path(path="$.assets[0].tag", equals="LT-1001")
- verify: json_path(path="$.assets[1].tag", equals="LT-1005")
- verify: json_path(path="$.assets[3].tag", equals="PR-4001")

### device-in-repair

- on: [list-my-assets](list-my-assets.md)
- trigger: Casey looks at the laptop being repaired
- does: answers 200 and names the kind and the status in lowercase without their enum prefix
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/assets")
- verify: json_path(path="$.assets[1].kind", equals="laptop")
- verify: json_path(path="$.assets[1].status", equals="in_repair")
- verify: json_path(path="$.assets[1].location", equals="Paris HQ, repair bench")
