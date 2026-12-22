# Ticket Work

Ticket Work is one ticket's page, where an agent triages, assigns, asks, notes and finishes it.

An agent opens a ticket from the queue. The page shows who opened it, who holds it, its two deadlines, its description, comments and history. Each button changes one thing and says what it did. This page covers the changes an agent makes to one ticket.

## Lifecycle

A ticket moves forward, and a finished ticket stays finished.

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> Triaged
    Open --> InProgress
    Triaged --> InProgress
    Triaged --> PendingCustomer
    InProgress --> PendingCustomer
    PendingCustomer --> InProgress
    InProgress --> Resolved
    PendingCustomer --> Resolved
    Resolved --> Closed
    Open --> Cancelled
    Triaged --> Cancelled
    InProgress --> Cancelled
    PendingCustomer --> Cancelled
    Resolved --> Cancelled
    Closed --> [*]
    Cancelled --> [*]
```

## Feature

The page puts the two clocks above the work, so an agent sees how much time is left.

"First response" and "Resolution" each show the time left, the time since it passed, or that the clock is paused. A finished clock shows whether the deadline was met or missed. The first response clock stops at the first comment of an agent or when the ticket leaves "Open" and "Triaged". The resolution clock pauses while the ticket waits for the customer.

A customer's reply moves a "Pending customer" ticket back to "In progress". A "Resolved" ticket closes by itself after three days, and the customer can reopen it before that. An admin sees a link "Audit log".

A change carries what the agent typed or picked.

```text
person      an agent of the desk
status      where the ticket moves
note        a line kept with a move
reason      why a ticket is cancelled
text        the words of a comment
visibility  public or internal
files       the files of a comment
device      a device of the inventory
article     a published article
```

## Contract

Every change shows a short message and adds a line to "History" with who, what and when.

### `assign`

Gives the ticket to the agent or to a colleague, so one person answers for it.

For the agent.

- `person`: the agent, with "Assign to me", or a colleague picked under "Assign to".

Returns "Assigned to you." or "Assignment saved." The ticket takes that person's team. An "Open" ticket becomes "Triaged".

#### Failure modes

- When no colleague is picked: the page reads "Choose who takes the ticket."
- When the ticket is finished: the buttons are not there.

### `move`

Moves the ticket to the next status, so others see where it stands.

For the agent.

- `status`: one of the statuses the ticket may move to, under "Move to".
- `note`: an optional note for the history, kept with the ticket.

Returns "Status updated." and the new status beside the title.

#### Failure modes

- When no status is picked: the page reads "Choose the next status."
- When the ticket moved in between: the page shows the refusal and keeps the current status.

### `cancel`

Ends a ticket that needs no work, such as a double.

For the agent.

- `reason`: why it ends, kept as an internal comment.

Returns "Ticket cancelled." The status reads "Cancelled", and the work and comment forms are gone.

#### Failure modes

- When the ticket is already finished: the form is not there.

### `comment`

Writes on the ticket, so the customer is asked or IT keeps a note.

For the agent.

- `text`: up to 4000 characters. Picking a name under "Mention" writes `@` and the login, and that person is told.
- `visibility`: "Public", which the customer reads, or "Internal", which only agents read.
- `files`: each at most 10 MB.

Returns "Comment added." and the comment in "Conversation", with "Internal" marked. The customer is told of a public comment only.

#### Failure modes

- When the text is blank: the page reads "Write a comment first." and keeps what was typed.
- When a file is too large: the page reads "Files are limited to 10 MB." and names the file.
- When the file store refuses: the page reads "The file store refused the upload."
- When the service refuses the comment: the page says why and keeps the text and files.

### `link`

Ties a device or a published article to the ticket, so the next person finds it.

For the agent.

- `device`: picked under "Link a device", and removed with "Unlink".
- `article`: picked under "Link an article".

Returns "Device linked.", "Device unlinked." or "Article linked." and a card under "Devices" or "Articles".

#### Failure modes

- When nothing is picked: the page reads "Choose a device." or "Choose an article."
- When devices or articles cannot be read: the lists to pick from are empty, and the ticket stays usable.

### `watch`

Adds an agent who is told of changes without holding the ticket.

For the agent.

- `person`: picked under "Add a watcher".

Returns "Watcher added." or "Watcher removed." and the list under "Watchers".

#### Failure modes

- When nobody is picked: the page reads "Choose who should watch."

## Never knows

Ticket Work changes one ticket at a time and records who did it. It never knows which messages reach whom. That belongs to the desk services.
