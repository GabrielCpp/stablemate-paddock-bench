# Customer Desk

Customer Desk is the web page where a person asks IT for help and follows the answer.

A customer opens it when something breaks, when an agent asks a question, or when they want to know where a request stands. Agents work the same requests in another program. This page covers the parts, the interfaces between them, the path of one request, the invariants and what lies outside.

```mermaid
flowchart LR
    customer(["Customer"])
    provider(["Identity Provider"])
    desk(["Desk"])
    signin["Sign In"]
    ticket["Ticket"]
    list["Ticket List"]
    help["Help Centre"]
    inbox["Inbox"]
    devices["My Devices"]

    customer -- "1 visit" --> signin
    signin -- "2 sign-in" --> provider
    customer -- "3 request" --> ticket
    customer -- "4 filter" --> list
    list -- "5 choice" --> ticket
    customer -- "6 search" --> help
    ticket -- "7 title" --> help
    customer -- "8 reading" --> inbox
    inbox -- "9 link" --> ticket
    customer -- "10 device" --> devices
    devices -- "11 report" --> ticket
    ticket -- "12 change" --> desk
    desk -- "13 notice" --> inbox
```

## Parts

Six parts carry what a customer does, from signing in to hearing the answer.

- [Sign In](customer-desk/sign-in.md): who the customer is.
- [Ticket](customer-desk/ticket.md): one request, from opening it to reading that it is done.
- [Ticket List](customer-desk/ticket-list.md): every request of the customer, and the open ones at a glance.
- [Help Centre](customer-desk/help-centre.md): articles that may answer before anyone has to.
- [Inbox](customer-desk/inbox.md): what changed, and how the customer is told.
- [My Devices](customer-desk/my-devices.md): the equipment the customer holds.

## Interfaces

Each row is one arrow of the diagram. The page it links states the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | customer to sign in | a visit with no proof | the address asked for | [Sign In](customer-desk/sign-in.md) |
| 2 | sign in to identity provider | who the person is | a visit to the company's sign-in page and back | [Sign In](customer-desk/sign-in.md) |
| 3 | customer to ticket | a new request, a reply or a reopening | one form | [Ticket](customer-desk/ticket.md) |
| 4 | customer to ticket list | the status to keep | a choice and a button | [Ticket List](customer-desk/ticket-list.md) |
| 5 | ticket list to ticket | the ticket picked | a card that opens it | [Ticket](customer-desk/ticket.md) |
| 6 | customer to help centre | words and a category | a search form | [Help Centre](customer-desk/help-centre.md) |
| 7 | ticket to help centre | the title being typed | a list of articles beside the form | [Help Centre](customer-desk/help-centre.md) |
| 8 | customer to inbox | what was read and how to be told | buttons and a form | [Inbox](customer-desk/inbox.md) |
| 9 | inbox to ticket | the ticket a notice is about | a link | [Inbox](customer-desk/inbox.md) |
| 10 | customer to my devices | a visit | one page | [My Devices](customer-desk/my-devices.md) |
| 11 | my devices to ticket | the device with a problem | a new ticket with the device chosen | [My Devices](customer-desk/my-devices.md) |
| 12 | ticket to desk | what the customer wrote | a change to the ticket | [Ticket](customer-desk/ticket.md) |
| 13 | desk to inbox | what changed and who did it | a notice | [Inbox](customer-desk/inbox.md) |

## How it works

A request takes the same path, whatever it is about.

1. A customer comes in through [Sign In](customer-desk/sign-in.md) and lands on the page they asked for.
2. The customer writes a [Ticket](customer-desk/ticket.md), and the [Help Centre](customer-desk/help-centre.md) offers articles while they type the title.
3. The desk gives the ticket an id and deadlines, and an agent picks it up.
4. The agent answers or asks, and the [Inbox](customer-desk/inbox.md) tells the customer.
5. The customer replies on the ticket until it is resolved.
6. A resolved ticket closes by itself, unless the customer reopens it or writes again.

The table maps each use case of the two manuals to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](customer-desk/manuals/customer-desk.md#u1-sign-in-and-see-where-things-stand) sign in | the customer is known | [Sign In](customer-desk/sign-in.md) |
| [U2](customer-desk/manuals/customer-desk.md#u2-open-a-ticket-with-a-file) open a ticket | a ticket is made with a file | [Ticket](customer-desk/ticket.md) |
| [U3](customer-desk/manuals/customer-desk.md#u3-answer-an-agent) answer an agent | the ticket goes back to the agent | [Ticket](customer-desk/ticket.md) |
| [U4](customer-desk/manuals/customer-desk.md#u4-reopen-a-resolved-ticket) reopen | the ticket is open again | [Ticket](customer-desk/ticket.md) |
| [U5](customer-desk/manuals/customer-desk.md#u5-find-one-ticket-among-many) filter | the list is narrowed | [Ticket List](customer-desk/ticket-list.md) |
| [U6](customer-desk/manuals/customer-desk.md#u6-correct-a-form-the-desk-refused) a refused form | nothing is made | [Ticket](customer-desk/ticket.md) |
| [U7](customer-desk/manuals/customer-desk.md#u7-read-about-a-ticket-that-is-over) a ticket that is over | no reply is offered | [Ticket](customer-desk/ticket.md) |
| [U8](customer-desk/manuals/customer-desk.md#u8-follow-a-stale-link) a stale link | an error page shows | [Ticket](customer-desk/ticket.md) |
| [U9](customer-desk/manuals/customer-desk.md#u9-keep-going-while-a-part-of-the-desk-is-down) a part is down | the page keeps what it can | [Ticket](customer-desk/ticket.md) |
| [U1](customer-desk/manuals/customer-desk-help.md#u1-find-an-article) find an article | the articles are searched | [Help Centre](customer-desk/help-centre.md) |
| [U2](customer-desk/manuals/customer-desk-help.md#u2-say-whether-an-article-helped) rate | one vote is counted | [Help Centre](customer-desk/help-centre.md) |
| [U3](customer-desk/manuals/customer-desk-help.md#u3-report-a-problem-with-a-device) report a device | a ticket names the device | [My Devices](customer-desk/my-devices.md) |
| [U4](customer-desk/manuals/customer-desk-help.md#u4-read-what-changed) read a notice | the unread count drops | [Inbox](customer-desk/inbox.md) |
| [U5](customer-desk/manuals/customer-desk-help.md#u5-choose-how-to-be-told) choose channels | the choices are kept | [Inbox](customer-desk/inbox.md) |
| [U6](customer-desk/manuals/customer-desk-help.md#u6-leave-the-desk) sign out | the proof is dropped | [Sign In](customer-desk/sign-in.md) |

## Invariants

These hold whatever the parts are built from. Each one has the page that owns it.

- A customer reads only their own requests and those they were added to. [Ticket](customer-desk/ticket.md) owns it.
- A customer never sees an agent's internal note. [Ticket](customer-desk/ticket.md) owns it.
- A customer never sees the deadline for the first answer. [Ticket](customer-desk/ticket.md) owns it.
- Nobody is told about their own action. [Inbox](customer-desk/inbox.md) owns it.
- Every notice stays in the inbox, whatever channels the customer turns off. [Inbox](customer-desk/inbox.md) owns it.

## Outside

- **Customer**: a person of the company who needs help from IT.
- **Agent**: a person of IT who works the requests in the portal.
- **Identity Provider**: the company service that says who a person is.
- **Desk**: the services that keep requests, devices and articles, and send notices.

## Never knows

Customer Desk shows a customer their own requests and takes what they write. It never knows how an agent orders or works them. That belongs to the portal.
