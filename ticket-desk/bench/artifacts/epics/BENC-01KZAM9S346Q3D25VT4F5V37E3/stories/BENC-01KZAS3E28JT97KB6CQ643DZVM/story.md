---
type: story
id: BENC-01KZAS3E28JT97KB6CQ643DZVM
slug: withdraw-a-ticket
status: Not started
services: [ticket, mobile-gateway]
---
# Story: A customer withdraws a ticket they no longer need

## Dependencies

(none)

## Fixtures

(none)

## Context

People solve their own problem while a ticket waits, and today they cannot say so. Only an agent can
cancel a ticket, so the queue keeps requests nobody needs and their deadlines keep running. This story
lets the customer who filed a ticket withdraw it, through the calls the phone app makes. The button on
the phone and the web pages come in other stories.

A withdrawn ticket is a cancelled one. It is the customer who cancels, and they say why. The reason is
kept as the customer's own comment, starting with "Withdrawn: ", so the customer and the agents both
read it. An agent's cancel and its internal note do not change.

## Acceptance Criteria

- `POST /v1/tickets/{ticket_id}:withdraw` with a `reason` answers `200` with the ticket's card, whose
  status is Cancelled.
- The ticket read afterwards shows the reason as the customer's own comment, "Withdrawn: " and their
  words, and the customer's home counts one open ticket less.
- A reason that is missing, blank or longer than 500 characters is refused with `400`, and the ticket
  stays as it was.
- A ticket another customer filed is refused the way opening it again is refused, and so is one that
  does not exist.
- A ticket already closed or cancelled is refused the way a ticket too old to open again is refused,
  and gains no comment.
- An agent who did not file the ticket cannot withdraw it.

## Non-Functional Acceptance Criteria

(none)

## Technical Notes

- `proto/ticket/v1/ticket.proto` and `proto/mobilegateway/v1/` are the contracts, and `make gen` writes
  the Go code from them.
- `ticket/service/service.go` holds the calls that move a ticket.
- `mobile-gateway/service/service.go` holds what the phone's calls do.

## Implementation Status

- **Status**: Not started
