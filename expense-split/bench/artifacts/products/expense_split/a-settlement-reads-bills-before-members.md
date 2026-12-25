date: 2026-12-25
sources: BENC-01KYX0KQZJ1W3B35EVBW6602BA
status: settled

A settlement reads the bills of a group first and its members second, and rejects both the opposite order and a Firestore transaction.

The question was how the balances still add up to zero when someone joins and pays between the two reads. With members read first, a bill can name a payer who is not in the list. Nothing deletes a member, so with bills read first every payer is in the later list. A transaction gives the same with more machinery.

A bill whose payer is still missing from the list is bad data. The request fails with the usual 500 and a log line. Skipping the bill is rejected because the balances would be wrong in silence, and splitting it is rejected because the total would not be zero.

Decided by Q5 and Q6 of the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA: the grill recommended both and the owner accepted.

At stake: the invariant that balances add up to zero. A story that lets a member leave a group has to open this decision again.
