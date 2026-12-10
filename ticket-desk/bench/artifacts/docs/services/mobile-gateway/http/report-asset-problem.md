---
type: endpoint
slug: report-asset-problem
title: report-asset-problem
---
# report-asset-problem

The "Report a problem" button on a device card. It opens a hardware ticket about that device in
one tap, and the answer is the new ticket's summary.

The gateway first reads the device, so the caller must be able to read it. It then opens a ticket
in the category `hardware`, linked to the device, with the priority `normal`. A title left empty
becomes `Problem with <tag>`. The description is the caller's text as sent.

The cases sign in as Casey, and each case that succeeds opens one more ticket of Casey's.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/assets/{asset_id}:reportProblem
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "TD-17", "title": "Problem with LT-1001", "status": "open", "statusLabel": "Received", "priority": "normal", "category": "hardware", "slaDue": null, "slaBreached": false, "updatedAt": "2026-10-26T10:10:00.123456789Z"}`
  - field: the body is the new ticket's summary, as [get-home](get-home.md) describes it
- status: 200 with a new hardware ticket of normal priority named after the device's tag, received and waiting for the desk
- arrange: body(field="description", value="The screen goes black when I move the lid.")
- verify: http_status(code=200, path="/v1/assets/AS-1:reportProblem")
- verify: json_path(path="$.title", matches="^Problem with [A-Z]{2}-[0-9]{4}$")
- verify: json_path(path="$.category", equals="hardware")
- verify: json_path(path="$.priority", equals="normal")
- verify: json_path(path="$.status", equals="open")
- capture: ticket_id from $.id
- errors: 403 when someone else holds the device
- arrange: body(field="description", value="It is broken.")
- verify: http_status(code=403, path="/v1/assets/AS-2:reportProblem")
- verify: json_path(path="$.message", equals="you cannot read asset AS-2")
- errors: 404 when no device has that id
- arrange: body(field="description", value="It is broken.")
- verify: http_status(code=404, path="/v1/assets/AS-404:reportProblem")
- verify: json_path(path="$.message", equals="asset AS-404 not found")
- auth: a signed-in caller who may read the device
- arrange: body(field="description", value="It is broken.")
- verify: http_status(code=401, path="/v1/assets/AS-1:reportProblem")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.ReportAssetProblem` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.ReportAssetProblem` @04e3f5cec4c4
- code: `repo://zeta/mobile-gateway/service/service.go::assetCard` @95099c714128
- moves: to [Ticket received](mobile-gateway.md#ticket-received)

## Invocations

### given-title

[Report with a title](../flows/report-with-a-title.md) takes this case.

- on: [report-asset-problem](report-asset-problem.md)
- trigger: Casey reports a problem with a device and writes a title
- does: answers 200 and keeps the title Casey wrote
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- arrange: body(field="title", value="Monitor flickers")
- verify: http_status(code=200, method="POST", path="/v1/assets/AS-1:reportProblem")
- verify: json_path(path="$.title", equals="Monitor flickers")
- capture: ticket_id from $.id
- moves: to [Ticket received](mobile-gateway.md#ticket-received)
