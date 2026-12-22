# Phone Desk

Phone Desk is the phone app a customer carries to ask IT for help and to follow the answer.

A customer opens it away from their desk to file a ticket, to reply to an agent or to see where a ticket stands. The app is called Ticket Desk on the phone. Agents do their work in another program. This page covers the parts, the interfaces between them, the path of one ticket, the invariants and what lies outside.

```mermaid
flowchart LR
    customer(["Customer"])
    support(["IT support"])
    account["Account"]
    home["Home"]
    ticket["Ticket"]
    form["Ticket Form"]
    article["Article"]
    device["Device"]
    inbox["Inbox"]

    customer -- "1 sign in" --> account
    customer -- "2 visit" --> home
    home -- "3 ticket" --> ticket
    home -- "4 newest" --> article
    customer -- "5 new ticket" --> form
    form -- "6 filed ticket" --> ticket
    form -- "7 suggestion" --> article
    device -- "8 problem" --> ticket
    form -- "9 chosen device" --> device
    support -- "10 notification" --> inbox
    inbox -- "11 open" --> ticket
    account -- "12 preferences" --> inbox
```

## Parts

Seven parts carry what a customer can do from their phone.

- [Account](phone-desk/account.md): who the customer is and how the app treats them.
- [Home](phone-desk/home.md): where things stand, on one screen.
- [Ticket](phone-desk/ticket.md): the list of tickets and one ticket with its replies.
- [Ticket Form](phone-desk/ticket-form.md): filing a new ticket, with photos.
- [Article](phone-desk/article.md): the help centre and what helped.
- [Device](phone-desk/device.md): the company devices the customer holds.
- [Inbox](phone-desk/inbox.md): what happened that the customer should know.

## Interfaces

Each row is one arrow of the diagram. The page it links states the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | customer to account | proof from the company sign-in | one visit to the sign-in page and back | [Account](phone-desk/account.md) |
| 2 | customer to home | a visit | one screen | [Home](phone-desk/home.md) |
| 3 | home to ticket | the ticket tapped | one tap | [Ticket](phone-desk/ticket.md) |
| 4 | home to article | the article tapped | one tap | [Article](phone-desk/article.md) |
| 5 | customer to ticket form | title, words, category, priority, device and photos | one form | [Ticket Form](phone-desk/ticket-form.md) |
| 6 | ticket form to ticket | the ticket just filed | the form gives way to the ticket | [Ticket](phone-desk/ticket.md) |
| 7 | ticket form to article | the title typed so far | a short list above the description | [Article](phone-desk/article.md) |
| 8 | device to ticket | a title and words about one device | one short form | [Device](phone-desk/device.md) |
| 9 | ticket form to device | the customer's own devices | a choice on the form | [Device](phone-desk/device.md) |
| 10 | IT support to inbox | what happened | one entry and one banner | [Inbox](phone-desk/inbox.md) |
| 11 | inbox to ticket | the ticket a notification is about | one tap | [Ticket](phone-desk/ticket.md) |
| 12 | account to inbox | which news the customer wants | one tick box per choice | [Account](phone-desk/account.md) |

## How it works

A ticket takes the same path, whether it starts from the form or from a device.

1. The customer proves who they are through [Account](phone-desk/account.md) and lands on [Home](phone-desk/home.md).
2. They file a ticket with the [Ticket Form](phone-desk/ticket-form.md) or from a [Device](phone-desk/device.md).
3. The [Ticket](phone-desk/ticket.md) shows it as Received, at the top of the list.
4. IT support works it, and the [Inbox](phone-desk/inbox.md) tells the customer what happened.
5. The customer opens the ticket and replies, or reopens it once it is resolved.
6. Before or instead of filing, they read an [Article](phone-desk/article.md) and say whether it helped.

The table maps each use case of the manual to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](phone-desk/manuals/phone-desk.md#u1-sign-in-and-see-where-things-stand) see where things stand | proof, then one screen of counts | [Home](phone-desk/home.md) |
| [U2](phone-desk/manuals/phone-desk.md#u2-open-a-ticket) open a ticket | the form is checked, then filed | [Ticket Form](phone-desk/ticket-form.md) |
| [U3](phone-desk/manuals/phone-desk.md#u3-report-a-problem-with-a-device) report a device | a ticket is filed for one device | [Device](phone-desk/device.md) |
| [U4](phone-desk/manuals/phone-desk.md#u4-answer-it-on-a-ticket) answer IT | a reply is added and the status moves | [Ticket](phone-desk/ticket.md) |
| [U5](phone-desk/manuals/phone-desk.md#u5-reopen-a-resolved-ticket) reopen | a resolved ticket is open again | [Ticket](phone-desk/ticket.md) |
| [U6](phone-desk/manuals/phone-desk.md#u6-find-help-and-say-whether-it-helped) find help | search, read, one vote | [Article](phone-desk/article.md) |
| [U7](phone-desk/manuals/phone-desk.md#u7-read-what-happened) read what happened | entries are marked read | [Inbox](phone-desk/inbox.md) |
| [U8](phone-desk/manuals/phone-desk.md#u8-come-back-to-the-app) come back | the app asks for news at once | [Inbox](phone-desk/inbox.md) |
| [U9](phone-desk/manuals/phone-desk.md#u9-carry-on-without-a-network) no network | nothing is sent and nothing typed is lost | [Ticket Form](phone-desk/ticket-form.md) |
| [U10](phone-desk/manuals/phone-desk.md#u10-change-the-settings-and-sign-out) settings and sign out | choices are saved, then the proof is dropped | [Account](phone-desk/account.md) |

## Invariants

These hold on every screen. Each one has the page that owns it.

- Nothing is shown or sent without a signed-in customer. [Account](phone-desk/account.md) owns it.
- A customer sees their own tickets and never an internal comment. [Ticket](phone-desk/ticket.md) owns it.
- What a customer typed stays on screen until it is sent. [Ticket Form](phone-desk/ticket-form.md) owns it.
- A screen that cannot load says so and offers **Retry**. [Home](phone-desk/home.md) owns it.

## Outside

- **Customer**: an employee who asks IT for help.
- **IT support**: the agents and programs that work tickets and send news.
- **Agent**: a person of IT who works tickets.
- **Identity Provider**: the company service where an employee proves who they are.
- **Ticket Desk**: the name the app carries on the phone.
- **Retry**: the button that loads a screen again.

## Never knows

Phone Desk shows a customer their own tickets, devices, news and help. It never knows how IT shares out the work or why an agent decided something. That belongs to IT support.
