story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
elements: SettleGroup, GetSettlement, ListMembers
status: accepted

The cents an expense leaves over go one to a share: the payer's first, then the others' in the order
`GET /groups/{groupId}/members` answers, from the top of that list. The rejected order is the one
`systems/expense-split/settlement.md` states, the members who joined after the payer and then round
to the first. The story's rule is "the payer first, then the others in the order the group lists its
members".

The list is in no order a person chose (the member page says "no set order"), so the settlement and
the member list have to read members the same way: a member listed before another in one answer is
before them in the other, at every later call.

The manual's U4 expects Chloe to owe 67 and Ana 66, which follows the rejected order. U4 has no
scenario until its owner corrects the manual or the story changes.
