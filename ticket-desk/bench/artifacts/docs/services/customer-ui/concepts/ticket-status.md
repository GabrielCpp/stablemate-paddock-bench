---
type: concept
slug: ticket-status
title: Ticket status
---
# Ticket status

A ticket moves through seven statuses. Agents move it forward. The customer can only reopen a
resolved one. The number is the value the [My tickets](../gui/screens/my-tickets.md) filter puts
in the address.

| Number | Label | Open | Takes replies | Can be reopened |
| --- | --- | --- | --- | --- |
| 1 | Open | yes | yes | no |
| 2 | Triaged | yes | yes | no |
| 3 | In progress | yes | yes | no |
| 4 | Pending customer | yes | yes | no |
| 5 | Resolved | no | yes | yes |
| 6 | Closed | no | no | no |
| 7 | Cancelled | no | no | no |

"Open" decides which tickets [Home](../gui/screens/home.md) lists and counts. "Pending customer"
means the agent waits for the customer's answer, and the customer's reply moves the ticket back
to the agent.

A ticket has a category, Hardware, Software, Access, Network or Other, and a priority, Low,
Normal, High or Critical. A customer opens tickets at Low or Normal only. Ticket ids read
`TD-<n>`.
