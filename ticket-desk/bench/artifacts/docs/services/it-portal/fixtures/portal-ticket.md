---
type: fixture
slug: portal-ticket
title: Fresh ticket
---
# Fresh ticket

A ticket nobody has touched, opened for this scenario alone, with the browser signed in as
Alex. The portal has no way to open a ticket: customers open them. So the fixture does what a
customer's portal does, through [a script](../ops/open-ticket.mjs) in this book. The script
signs the seeded customer `casey@example.com` in at the identity provider the way a browser
does, exchanges the code for the customer's token, and calls
`ticket.v1.TicketService/CreateTicket` on the ticket service with it. The ticket is Hardware,
Normal priority, Open and unassigned, with a title no other ticket holds.

- provides:
  - id — the new ticket's id
    - from: [open-ticket](#open-ticket)
    - read: id
  - title — the new ticket's title, `QA ticket <stamp>`
    - from: [open-ticket](#open-ticket)
    - read: title
  - stamp — the digits that make the title unique, the only word no other ticket's title holds
    - from: [open-ticket](#open-ticket)
    - read: stamp
- needs:
  - [Signed-in agent](portal-agent.md)
- lifetime: scenario

## Steps

### open-ticket

- kind: seed
- run: PATH="$HOME/.cache/it-portal-book/node/bin:$PATH" node docs/services/it-portal/ops/open-ticket.mjs
