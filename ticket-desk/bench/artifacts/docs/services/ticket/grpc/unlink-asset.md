---
type: rpc
slug: unlink-asset
title: UnlinkAsset
---
# UnlinkAsset

Staff remove a device from a ticket's device list. The asset service is not asked.

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/UnlinkAsset
- streaming: unary
- request:
  - field: `ticket_id`, `asset_id`
- response:
  - field: the updated Ticket with `assetIds`
- status: OK without the device when an agent unlinks it
- fixture: [asset-ticket](../fixtures/asset-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@asset-ticket.id")
- arrange: body(field="asset_id", value="AS-1")
- verify: json_path(path="$.assetIds", absent=True)
- status: PERMISSION_DENIED when a customer unlinks a device
- fixture: [asset-ticket](../fixtures/asset-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@asset-ticket.id")
- arrange: body(field="asset_id", value="AS-1")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- contract: repo://zeta/proto/ticket/v1/ticket.proto
