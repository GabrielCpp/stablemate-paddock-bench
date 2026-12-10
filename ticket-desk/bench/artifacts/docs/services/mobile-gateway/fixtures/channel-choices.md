---
type: fixture
slug: channel-choices
title: Channel choices
---
# Channel choices

Two lists of channel choices, as the phone's settings screen sends them. The first turns push off
and texts on for replies on a ticket, and asks to turn the in-app message off too. The second names
a kind of message the desk does not have. The step only prints them. It changes nothing.

- provides:
  - quiet_replies — one choice for `ticket.comment`: no push, a text, no in-app message
    - from: [print](#print)
    - read: quiet_replies
  - unknown_kind — one choice for the kind `ticket.unknown`
    - from: [print](#print)
    - read: unknown_kind

## Steps

### print

- kind: run
- run: printf '{"quiet_replies":[{"kind":"ticket.comment","push":false,"sms":true,"inApp":false}],"unknown_kind":[{"kind":"ticket.unknown","push":true,"sms":false,"inApp":true}]}'
