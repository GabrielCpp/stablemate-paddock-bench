story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
elements: GetSettlement, Balance
status: accepted

A balance is `{memberId, amountCents}` with a signed amount, positive when the member is owed and
negative when they owe, and the answer is a JSON array of them. The rejected shape is an amount never
below zero beside an `owed` flag and a `groupId`, which `systems/expense-split/settlement.md` states.

The story's first acceptance criterion asks for a signed amount, and the story is what is being
built. The system page still states the other shape and is for its owner to correct.

The balances come in the order the members joined, as the system page states. The member list is in
no set order, so the settlement sorts by when each member joined. Spare cents still follow the
member list.
