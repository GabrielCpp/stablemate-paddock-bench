---
type: endpoint
slug: get-asset
title: get-asset
---
# get-asset

One device's card. A customer reads only a device they hold. Staff read every device.

A card holds the device's id, its asset tag, its kind (`laptop`, `monitor`, `phone`,
`peripheral` or `license`), its model, its status (`in_stock`, `assigned`, `in_repair` or
`retired`), where it is, and when its warranty ends. A warranty end the inventory does not know is
`null`.

The cases sign in as Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/assets/{asset_id}
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "AS-1", "tag": "LT-1001", "kind": "laptop", "model": "ThinkBook 14", "status": "assigned", "location": "Paris HQ, desk 4B", "warrantyEnd": "2026-11-24T10:00:00Z"}`
- status: 200 with the device card
- verify: http_status(code=200, method="GET", path="/v1/assets/AS-1")
- verify: json_path(path="$.id", matches="^AS-[0-9]+$")
- errors: 403 when someone else holds the device
- verify: http_status(code=403, path="/v1/assets/AS-2")
- verify: json_path(path="$.message", equals="you cannot read asset AS-2")
- errors: 404 when no device has that id
- verify: http_status(code=404, path="/v1/assets/AS-404")
- verify: json_path(path="$.message", equals="asset AS-404 not found")
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/assets/AS-1")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.GetAsset` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.GetAsset` @04e3f5cec4c4
- code: `repo://zeta/mobile-gateway/service/service.go::ts` @95099c714128

## Invocations

### laptop-card

- on: [get-asset](get-asset.md)
- trigger: Casey opens the laptop LT-1001
- does: answers 200 with the device's tag, kind, model, status and location
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/assets/AS-1")
- verify: json_path(path="$.tag", equals="LT-1001")
- verify: json_path(path="$.kind", equals="laptop")
- verify: json_path(path="$.model", equals="ThinkBook 14")
- verify: json_path(path="$.status", equals="assigned")
- verify: json_path(path="$.location", equals="Paris HQ, desk 4B")

### warranty-end

- on: [get-asset](get-asset.md)
- trigger: Casey opens the monitor MN-2001
- does: answers 200 with the day the warranty ends
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/assets/AS-6")
- verify: json_path(path="$.tag", equals="MN-2001")
- verify: json_path(path="$.warrantyEnd", matches="^20[0-9]{2}-[0-9]{2}-[0-9]{2}T")
