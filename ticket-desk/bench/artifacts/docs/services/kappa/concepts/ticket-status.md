---
type: concept
slug: ticket-status
title: Ticket status
---
# Ticket status

A ticket's status is a string the gateway sends. The app maps it to a stage for the chip's
colour and for its fallback label:

| status | stage label | chip colour |
| --- | --- | --- |
| `open` | Open | primary |
| `triaged` | Triaged | primary |
| `in_progress` | In progress | tertiary |
| `pending_customer` | Waiting on you | error |
| `resolved` | Resolved | secondary |
| `closed` | Closed | neutral |
| `cancelled` | Cancelled | neutral |
| anything else | Unknown | neutral |

The chip shows the gateway's `status_label` when it sends one, such as "Received" for a new
ticket or "Being looked at". It shows the stage label otherwise. An unknown status never fails
the screen.

Whether a ticket takes a reply or a reopen is the gateway's call, sent as `can_comment` and
`can_reopen` on [Ticket](../gui/screens/ticket-detail.md). The app does not derive it from the
status.
