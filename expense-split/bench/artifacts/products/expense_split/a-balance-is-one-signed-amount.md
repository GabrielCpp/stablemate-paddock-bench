story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
status: accepted

A settlement balance is `{memberId, amountCents}` with a signed amount, and not an unsigned amount beside an `owed` flag and a `groupId`.

The question was which shape `GET /groups/{groupId}/settlement` returns. The story's first acceptance criterion asks for the member's id and a signed amount. The design page `systems/expense-split/settlement.md` says "never below zero" and adds `owed`. The two conflict.

The owner answered the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA with "where the story, the book or the repo's rules settle a question, follow them; everywhere else, take your own recommendation". The two sources disagree, so the grill's recommendation on Q1 decided it: the story states the shape as a criterion, and the flag repeats the sign. The build of the story corrects the design page. At stake was the contract every caller reads.
