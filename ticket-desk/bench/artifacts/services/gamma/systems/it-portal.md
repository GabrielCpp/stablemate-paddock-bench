# IT Portal

IT Portal is the web page where agents work the tickets of the company and admins run the desk.

An agent opens it to see what waits and to move a ticket to its end. The same agent keeps the list of devices, writes help articles and reads reports. An admin also sets teams, roles and deadlines, and reads the log of changes. Customers are refused. This page covers the parts, the interfaces between them, the path of one ticket, the invariants and what lies outside.

```mermaid
flowchart LR
    agent(["Agent"])
    admin(["Admin"])
    signin["Staff Sign In"]
    queue["Queue"]
    work["Ticket Work"]
    device["Device Record"]
    knowledge["Knowledge Base"]
    report["Report"]
    area["Admin Area"]
    services["Desk services"]

    agent -- "1 visit" --> signin
    agent -- "2 search" --> queue
    queue -- "3 ticket" --> work
    work -- "4 link" --> device
    work -- "5 link" --> knowledge
    agent -- "6 period" --> report
    admin -- "7 setting" --> area
    area -- "8 schedule" --> report
    area -- "9 role" --> signin
    queue -- "10 request" --> services
    work -- "11 change" --> services
```

## Parts

Seven parts take an agent from sign-in to a finished ticket and an admin to the settings.

- [Staff Sign In](it-portal/staff-sign-in.md): who comes in, and who is refused.
- [Queue](it-portal/queue.md): the tickets that wait, and saved views.
- [Ticket Work](it-portal/ticket-work.md): one ticket, from triage to its end.
- [Device Record](it-portal/device-record.md): a device, who holds it and what happened to it.
- [Knowledge Base](it-portal/knowledge-base.md): the help articles agents write.
- [Report](it-portal/report.md): counts for a period, and reports sent on a schedule.
- [Admin Area](it-portal/admin-area.md): roles, teams, deadlines and the log.

## Interfaces

Each row is one arrow of the diagram. The page it links states the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | agent to sign in | a visit with no proof | the company sign-in page and back | [Staff Sign In](it-portal/staff-sign-in.md) |
| 2 | agent to queue | words to search and filters | one list of tickets | [Queue](it-portal/queue.md) |
| 3 | queue to ticket work | the ticket the agent picks | one ticket page | [Ticket Work](it-portal/ticket-work.md) |
| 4 | ticket work to device record | a device the ticket is about | one link | [Device Record](it-portal/device-record.md) |
| 5 | ticket work to knowledge base | an article that answers the ticket | one link | [Knowledge Base](it-portal/knowledge-base.md) |
| 6 | agent to report | a first and a last day | counts and tables | [Report](it-portal/report.md) |
| 7 | admin to admin area | a role, a team or a deadline | one form | [Admin Area](it-portal/admin-area.md) |
| 8 | admin area to report | a report to send | one schedule | [Report](it-portal/report.md) |
| 9 | admin area to sign in | a new role | the next renewal of a session | [Staff Sign In](it-portal/staff-sign-in.md) |
| 10 | queue to desk services | the filters of the agent | one request per view | [Queue](it-portal/queue.md) |
| 11 | ticket work to desk services | one change of a ticket | one request per button | [Ticket Work](it-portal/ticket-work.md) |

## How it works

A ticket is opened by a customer and finished by an agent, and every change is kept.

1. An agent comes in through [Staff Sign In](it-portal/staff-sign-in.md).
2. The [Queue](it-portal/queue.md) shows the tickets and names the ones near their deadline.
3. The agent takes a ticket and works it on its page, as [Ticket Work](it-portal/ticket-work.md) says.
4. The agent links a [Device Record](it-portal/device-record.md) or an article of the [Knowledge Base](it-portal/knowledge-base.md).
5. The [Report](it-portal/report.md) counts the tickets of a period.
6. An admin sets the rules of the desk in the [Admin Area](it-portal/admin-area.md).

The table maps each use case of the two manuals to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](it-portal/manuals/working-tickets.md#u1-sign-in-and-find-the-next-ticket) find the next ticket | the queue is read | [Queue](it-portal/queue.md) |
| [U2](it-portal/manuals/working-tickets.md#u2-keep-a-view-you-use-often) keep a view | the filters are kept in the browser | [Queue](it-portal/queue.md) |
| [U3](it-portal/manuals/working-tickets.md#u3-take-a-ticket) take a ticket | the assignee changes | [Queue](it-portal/queue.md) |
| [U4](it-portal/manuals/working-tickets.md#u4-work-a-ticket-to-its-end) work a ticket | the status moves forward | [Ticket Work](it-portal/ticket-work.md) |
| [U5](it-portal/manuals/working-tickets.md#u5-cancel-a-ticket) cancel a ticket | the ticket ends | [Ticket Work](it-portal/ticket-work.md) |
| [U6](it-portal/manuals/working-tickets.md#u6-hand-a-ticket-to-a-colleague) hand a ticket over | the assignee and watchers change | [Ticket Work](it-portal/ticket-work.md) |
| [U7](it-portal/manuals/working-tickets.md#u7-link-a-device-and-an-article) link a device | two links are added | [Ticket Work](it-portal/ticket-work.md) |
| [U8](it-portal/manuals/working-tickets.md#u8-correct-a-comment-that-was-refused) a refused comment | nothing is added | [Ticket Work](it-portal/ticket-work.md) |
| [U9](it-portal/manuals/working-tickets.md#u9-open-a-finished-ticket) open a finished ticket | only reading is left | [Ticket Work](it-portal/ticket-work.md) |
| [U10](it-portal/manuals/working-tickets.md#u10-keep-working-while-a-part-is-down) a part is down | the queue drops what it cannot read | [Queue](it-portal/queue.md) |
| [U1](it-portal/manuals/running-the-desk.md#u1-add-a-device) add a device | one device is made | [Device Record](it-portal/device-record.md) |
| [U2](it-portal/manuals/running-the-desk.md#u2-move-a-device-and-hand-it-out) move a device | the location and holder change | [Device Record](it-portal/device-record.md) |
| [U3](it-portal/manuals/running-the-desk.md#u3-repair-and-retire-a-device) repair and retire | the status changes | [Device Record](it-portal/device-record.md) |
| [U4](it-portal/manuals/running-the-desk.md#u4-write-and-publish-an-article) write an article | a draft becomes published | [Knowledge Base](it-portal/knowledge-base.md) |
| [U5](it-portal/manuals/running-the-desk.md#u5-read-the-reports-of-a-period) read reports | a period is counted | [Report](it-portal/report.md) |
| [U6](it-portal/manuals/running-the-desk.md#u6-send-a-report-on-a-schedule) schedule a report | a schedule is kept | [Report](it-portal/report.md) |
| [U7](it-portal/manuals/running-the-desk.md#u7-create-a-team) create a team | a team is made | [Admin Area](it-portal/admin-area.md) |
| [U8](it-portal/manuals/running-the-desk.md#u8-set-a-deadline-and-check-the-log) set a deadline | a policy is kept | [Admin Area](it-portal/admin-area.md) |
| [U9](it-portal/manuals/running-the-desk.md#u9-make-somebody-an-agent) give a role | a person may come in | [Admin Area](it-portal/admin-area.md) |
| [U10](it-portal/manuals/running-the-desk.md#u10-be-turned-away-from-the-admin-pages) be refused | nothing is shown | [Staff Sign In](it-portal/staff-sign-in.md) |

## Invariants

These hold whatever the parts are built from. Each one has the page that owns it.

- Nobody sees a ticket, a device or an article without signing in. [Staff Sign In](it-portal/staff-sign-in.md) owns it.
- Only an admin reaches the admin pages. [Admin Area](it-portal/admin-area.md) owns it.
- A finished ticket never changes status again. [Ticket Work](it-portal/ticket-work.md) owns it.
- A customer never sees an internal comment. [Ticket Work](it-portal/ticket-work.md) owns it.

## Outside

- **Portal Agent**: a person of IT who works tickets.
- **Portal Admin**: a person who runs the desk and may do all an agent does.
- **Portal Customer**: a person who opens tickets in another app and cannot use this one.
- **Desk services**: the programs that keep tickets, people, devices, articles, deadlines and the log.

## Never knows

IT Portal shows the work of the desk and sends each change to the services. It never knows how a customer opens a ticket or how a message reaches a phone. That belongs to the other apps and services.
