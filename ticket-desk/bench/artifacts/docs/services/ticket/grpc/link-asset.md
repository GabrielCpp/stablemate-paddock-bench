---
type: rpc
slug: link-asset
title: LinkAsset
---
# LinkAsset

Staff link a device from the asset service to a ticket. The ticket service asks the asset service for the device first, with the caller's token, and refuses one that does not exist. A device already linked stays linked once.

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/LinkAsset
- streaming: unary
- request:
  - field: `ticket_id`, `asset_id` (an asset service id such as `AS-1`)
- response:
  - field: the updated Ticket with `assetIds`
- status: OK with the device listed when an agent links a seeded device
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="asset_id", value="AS-2")
- verify: json_path(path="$.assetIds[0]", equals="AS-2")
- status: OK with one entry when the device is already linked
- fixture: [asset-ticket](../fixtures/asset-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@asset-ticket.id")
- arrange: body(field="asset_id", value="AS-1")
- verify: count(subject="$.assetIds", equals=1)
- status: NOT_FOUND when the asset service has no such device
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="asset_id", value="AS-999999")
- verify: grpc_status(code="NOT_FOUND")
- status: PERMISSION_DENIED when a customer links a device
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="asset_id", value="AS-1")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- code: repo://zeta/ticket/app/container.go@cb2d7d23c068
- contract: repo://zeta/proto/ticket/v1/ticket.proto
