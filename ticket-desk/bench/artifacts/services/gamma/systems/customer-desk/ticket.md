# Ticket

A ticket is one request of a customer to IT, with its status, its files and its conversation.

A customer makes one when something breaks and comes back to it until it is done. Each ticket has an id, a title, a description, a category, a priority, a deadline to resolve it and a status. This page covers what a status means, how it moves and what the customer can do.

## Lifecycle

An agent moves a ticket forward. The customer moves it in two places only: a reply while the desk waits, and a reopening.

```mermaid
stateDiagram-v2
    [*] --> open: new_ticket
    open --> triaged: agent
    triaged --> in_progress: agent
    in_progress --> pending_customer: agent asks
    pending_customer --> in_progress: reply
    in_progress --> resolved: agent
    resolved --> open: reopen
    resolved --> closed: three quiet days
    open --> cancelled: agent
```

## What a status means

The page names the status beside the title, so the customer knows who has to act next.

| Label | What it means to the customer |
| --- | --- |
| Open | IT has the request and nobody has sorted it yet. |
| Triaged | A team or an agent has it. |
| In progress | An agent works on it. |
| Pending customer | IT waits for the customer's answer. |
| Resolved | IT says it is fixed. The customer can reopen it. |
| Closed | It is over. A new problem needs a new ticket. |
| Cancelled | IT dropped it. |

## The deadline

The page shows one deadline, the one to resolve the request. A customer never sees the deadline for the first answer. The desk counts business hours in the company time zone.

| Text after "Resolution" | When |
| --- | --- |
| due in 3 h | the desk still has that long |
| breached 3 h ago | the deadline passed |
| paused, 3 h left | the desk waits for the customer, and the time left stays the same |
| met | the desk resolved it in time |
| no deadline | no deadline is set yet |

A ticket resolved after its deadline reads breached, never met.

## Contract

The customer has one item to make a ticket and three to live with it.

### `new_ticket(title, description, category, priority, device, files)`

Makes a ticket from the form and shows its page.

For the customer.

- `title`: one line that names the problem, required, at most 200 characters.
- `description`: what happened, at most 8000 characters.
- `category`: Hardware, Software, Access, Network or Other. Software unless the customer picks another.
- `priority`: Low or Normal. Normal unless the customer picks Low.
- `device`: one of the customer's devices, or none.
- `files`: files of at most 10 MB each, sent as soon as they are picked.

Returns the new ticket's page, with its id, the status Open, its files and no comment.

#### Failure modes

- When the title is empty: the browser keeps the form and asks for the field.
- When the title is only spaces: the page warns "A title is required." and makes no ticket.
- When the desk refuses the text, as a title over 200 characters: the page shows why and keeps what was typed.
- When a file is over 10 MB: the page names the file with "Files are limited to 10 MB." and does not list it.
- When a file is empty: the page names it with "Choose a file to upload."

### `read(ticket)`

Shows one ticket: its title, status, priority, id, category, opening time, agent, deadline, description, files and comments.

For the customer.

- `ticket`: the id, as in the address of the page.

Returns the page. A file the desk found safe is a download link. A file it is still checking reads Scanning, and one it refused reads Blocked, and neither is a link. A comment shows its writer's name and time. An internal note never shows.

#### Failure modes

- When no ticket has the id: an error page shows 404 and a link "Back to the home page".
- When the ticket is another customer's: an error page shows 403 and nothing of the ticket.
- When the deadline service is down: the page shows the deadline the ticket already carries.
- When the file service is down: the page shows no files and keeps the rest.
- When the ticket service is down: an error page shows in place of the ticket.

### `reply(text, files)`

Adds the customer's comment to the conversation.

For the customer.

- `text`: what the customer says, required, at most 4000 characters.
- `files`: files of at most 10 MB each.

Returns the page with "Reply sent.", the new comment and an empty field. A reply to a ticket that is Pending customer moves it to In progress. A resolved ticket stays Resolved, and one with a reply does not close by itself. A ticket that is Closed or Cancelled offers no reply field.

#### Failure modes

- When the text is empty: the browser keeps the form and asks for the field.
- When the text is only spaces: the page warns "Write a reply first." and adds nothing.
- When another change reaches the ticket at the same moment: the page shows why, adds nothing and keeps the text.

### `reopen(ticket)`

Puts a resolved ticket back to Open because the problem is not fixed.

For the customer.

- `ticket`: the resolved ticket on the page.

Returns the page with "Ticket reopened.", the status Open and no reopen button. Only a resolved ticket offers the button "Reopen this ticket". A resolved ticket closes by itself after three days without a word from the customer.

#### Failure modes

- When the ticket closed while the page was open: the page shows why it cannot be reopened.

## Never knows

A ticket holds one request and what the customer and the agent said of it. It never knows how the desk picks who works it. That belongs to the portal.
