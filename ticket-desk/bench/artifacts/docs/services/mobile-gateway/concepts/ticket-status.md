---
type: concept
slug: ticket-status
title: Ticket status
---
# Ticket status

A ticket moves through seven statuses. The phone shows each with a label written for the
customer, and the status decides what the customer can still do with the ticket.

| `status` | `statusLabel` | open | `canComment` | `canReopen` |
| --- | --- | --- | --- | --- |
| `open` | Received | yes | yes | no |
| `triaged` | Being looked at | yes | yes | no |
| `in_progress` | In progress | yes | yes | no |
| `pending_customer` | Waiting for you | yes | yes | no |
| `resolved` | Resolved | no | yes | yes |
| `closed` | Closed | no | no | no |
| `cancelled` | Cancelled | no | no | no |

- **open** decides what the [home screen](../http/get-home.md) lists. A resolved ticket is no
  longer open, even though its customer can still reopen it.
- **`canComment`** is false only once the ticket is closed or cancelled. The ticket service refuses
  a reply to such a ticket with 400.
- **`canReopen`** is true only while the ticket is resolved. The ticket service also refuses a
  reopen more than 7 days after the ticket was resolved, and a reopen by anyone but the customer.

A status the gateway does not know keeps its own name as its label.

A customer's reply to a ticket that is waiting for them moves it back to `in_progress`. A reopen
moves a resolved ticket back to `open`. Every other move is an agent's, outside the phone.

Priority is one of `low`, `normal`, `high` and `critical`. Category is one of `hardware`,
`software`, `access`, `network` and `other`.

- code: `repo://zeta/mobile-gateway/domain/labels.go::StatusLabel` @4a3f6b575d4c
