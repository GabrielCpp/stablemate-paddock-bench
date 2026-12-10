---
type: rpc
slug: link-article
title: LinkArticle
---
# LinkArticle

Staff link a knowledge article to a ticket by its id. The id is not checked against the knowledge service. An article already linked stays linked once.

- server: [ticket](ticket.md)
- name: ticket.v1.TicketService/LinkArticle
- streaming: unary
- request:
  - field: `ticket_id`, `article_id` (required)
- response:
  - field: the updated Ticket with `articleIds`
- status: OK with the article listed when an agent links it
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="article_id", value="KB-QA-1")
- verify: json_path(path="$.articleIds[0]", equals="KB-QA-1")
- status: INVALID_ARGUMENT when the article id is empty
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $ALEX_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="article_id", value="")
- verify: grpc_status(code="INVALID_ARGUMENT")
- status: PERMISSION_DENIED when a customer links an article
- fixture: [open-ticket](../fixtures/open-ticket.md)
- arrange: header(name="authorization", value="Bearer $CASEY_TOKEN")
- arrange: body(field="ticket_id", value="@open-ticket.id")
- arrange: body(field="article_id", value="KB-QA-1")
- verify: grpc_status(code="PERMISSION_DENIED")
- code: repo://zeta/ticket/server/server.go@e394214e73c1
- code: repo://zeta/ticket/service/service.go@2321e86b165c
- contract: repo://zeta/proto/ticket/v1/ticket.proto
