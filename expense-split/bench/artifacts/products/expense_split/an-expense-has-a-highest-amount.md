date: 2026-12-25
sources: BENC-01KYX0KQZJ1W3B35EVBW6602BA
status: settled

One expense is at most 1000000000000 cents, and a settlement whose expenses add up to more than an `int64` holds fails with the generic `500`. Adding the amounts up with no guard, which Q8 of the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA had accepted, is rejected.

The question was what happens with very large amounts. The code review of the story showed that two expenses of 9223372036854775807 cents turn the friend who is owed everything into one who owes, with a `200`. The owner asked for every finding that holds to be fixed.

The maximum stops such an expense where it is recorded, and the friend reads which amounts are allowed. Its value is ours: ten billion of a currency with cents is far above any real bill, and a group needs over nine million such expenses to reach the end of an `int64`. The check in the split stays for expenses stored before the maximum. It compares the total of the group, so the answer does not depend on the order the expenses are read in.

Still accepted: a settlement reads every expense of the group on each request, and no running balance is stored. At stake: nobody has scheduled a measured group size at which that is too slow, and `ostler backlog add` refused the item because `agents.yml` sets no `repo.id_prefix`.
