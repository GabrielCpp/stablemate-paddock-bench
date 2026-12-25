date: 2026-12-25
sources: BENC-01KYX0KQZJ1W3B35EVBW6602BA
status: settled

A settlement answers a bare JSON array of `{memberId, amountCents}` with a signed amount, and rejects the unsigned `amountCents` with an `owed` flag and a `groupId` that `settlement.md` described before this story.

The question was which of the two shapes to build. The acceptance criteria of story BENC-01KYX0KQZJ1W3B35EVBW6602BA ask for "a signed amount in cents", and the owner answered the grill of that story with: follow the story where it settles a question (Q1). A reader can add the amounts up and see zero.

The array is bare, and an object that wraps it is rejected, because `GET /groups/{groupId}/members` answers a bare array (Q4, the grill's recommendation, which the owner accepted).

A blank group id answers 404, and the 400 that `GET /groups/{groupId}/members` gives is rejected, because the story names 404 only and a blank id names no group (Q9, accepted the same way).

At stake: every client reads this shape, so changing it later breaks them.
