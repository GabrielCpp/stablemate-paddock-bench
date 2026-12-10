---
type: grpc-server
slug: ticket
title: Ticket service
---
# Ticket service

The ticket service is where IT support tickets live. Customers open tickets and follow them. Agents triage, assign, work and resolve them. The service answers `ticket.v1.TicketService` over plaintext gRPC on port 50051, with the standard health service and reflection beside it. Its records are tickets, comments and history entries in the `tickets` DynamoDB table. It asks the user service who callers and named people are, and the asset service whether a device exists.

Read [ticket lifecycle](../concepts/ticket-lifecycle.md) for the statuses and the moves between them, [who may do what](../concepts/access.md) for the roles, and [pages](../concepts/pagination.md) for how lists are cut. The [stack runbook](../ops/stack.md) brings the service up with its seeded accounts and tickets.

- serves: ticket.v1.TicketService
- contract: repo://zeta/proto/ticket/v1/ticket.proto
- code: repo://zeta/ticket/app/container.go@cb2d7d23c068
- detail: [ticket lifecycle](../concepts/ticket-lifecycle.md)
- detail: [who may do what](../concepts/access.md)
- detail: [pages](../concepts/pagination.md)
- entry-url: grpc://localhost:50051
- working-directory: repo://zeta

## RPCs

- [create-ticket](create-ticket.md)
- [get-ticket](get-ticket.md)
- [list-tickets](list-tickets.md)
- [list-my-tickets](list-my-tickets.md)
- [search-tickets](search-tickets.md)
- [update-ticket](update-ticket.md)
- [assign-ticket](assign-ticket.md)
- [transition-ticket](transition-ticket.md)
- [reopen-ticket](reopen-ticket.md)
- [cancel-ticket](cancel-ticket.md)
- [add-comment](add-comment.md)
- [list-comments](list-comments.md)
- [list-history](list-history.md)
- [add-watcher](add-watcher.md)
- [remove-watcher](remove-watcher.md)
- [link-asset](link-asset.md)
- [unlink-asset](unlink-asset.md)
- [link-article](link-article.md)
- [get-queue-summary](get-queue-summary.md)
- [sync-sla](sync-sla.md)
