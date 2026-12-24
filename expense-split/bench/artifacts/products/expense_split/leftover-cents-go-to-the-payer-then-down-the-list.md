story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
status: accepted

The leftover cents of a bill go one each to the payer, then to the other members from the top of the member list, and not to the members who joined after the payer with a wrap to the first.

The question was who takes the second and later cents. The story's Context gives the first rule. The design page `systems/expense-split/settlement.md` and case U4 of the manual give the second. When Ben pays 200 for Ana, Ben and Chloe, the balances are Ana -67, Ben 133, Chloe -66 by the rule taken, and Ana -66, Chloe -67 by the one rejected.

The owner answered the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA with "where the story, the book or the repo's rules settle a question, follow them; everywhere else, take your own recommendation". The two sources disagree, so the grill's recommendation on Q2 decided it: the story being built states the rule. The accepted cost is that members early in the list pay slightly more over many bills. The build of the story corrects the design page and U4. The story's own example of 100 cents fits both rules, so a test needs a bill with two leftover cents and a payer who is not first.
