story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
status: accepted

A settlement reads the expenses of the group first and its members second, and does not use a Firestore read transaction.

The question was what happens when a person joins and records a bill between the two reads. Read members first, and that payer is missing from the list, so the balances no longer add up to zero. No call removes a member, so with the expenses read first every payer is in the later list. A payer still missing means corrupt data: the service logs it and answers 500, and never returns balances that do not add up.

The owner answered the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA with "where the story, the book or the repo's rules settle a question, follow them; everywhere else, take your own recommendation". Neither covers it, so the grill's recommendation on Q5 decided it. The order stops being enough on the day a member can be removed.
