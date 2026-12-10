---
type: concept
slug: ticket-lifecycle
title: Ticket lifecycle
---
# Ticket lifecycle

A ticket moves through seven statuses. It starts **open** when a customer opens it, or when an agent opens it for a customer at any priority below critical. An agent who opens a critical ticket for a customer takes it straight to **in progress**, assigned to that agent and their team.

| From | Allowed next statuses |
| --- | --- |
| open | triaged, in progress |
| triaged | in progress, pending customer |
| in progress | pending customer, resolved |
| pending customer | in progress, resolved |
| resolved | closed |

Staff move a ticket with [TransitionTicket](../grpc/transition-ticket.md). Three other paths move it too:

- [AssignTicket](../grpc/assign-ticket.md) turns an open ticket into a triaged one.
- A customer's reply through [AddComment](../grpc/add-comment.md) on a ticket pending the customer moves it back to in progress, so the agent sees the ball is in their court again.
- [ReopenTicket](../grpc/reopen-ticket.md) lets the customer send a resolved ticket back to open within the reopen window, seven days by default.

**Closed** and **cancelled** are terminal. A terminal ticket takes no assignment, no comment and no further move. [CancelTicket](../grpc/cancel-ticket.md) cancels any ticket that is not terminal yet.

The `autoclose` handler runs beside the server. Every minute it closes each resolved ticket whose resolution is older than `TICKET_AUTOCLOSE_AFTER`, 72 hours by default, as the actor `svc:autoclose`. A ticket that changed under it in the meantime is skipped until the next pass.

Every change through the service bumps the ticket's version and is refused if another change landed first. Each changed field is written to the ticket's history, read with [ListHistory](../grpc/list-history.md).

- code: repo://zeta/ticket/domain/transitions.go@4f46bf14a03b
- code: repo://zeta/ticket/handlers/autoclose.go@800d05083dbb
