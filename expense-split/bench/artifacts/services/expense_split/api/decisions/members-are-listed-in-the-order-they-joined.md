story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
elements: GatherMembers
status: accepted

`MemberRepository.ListByGroup` sorts the members by `CreatedAt`, then by id, in memory, and does not leave Firestore's document order or sort in the settlement alone.

The question was what "the order the group lists its members" means in the story, since leftover cents follow it. Today `api/internal/io/db/member_repository.go` has no sort, so members come back by document id, a random UUID. The design page `systems/expense-split/settlement.md` says balances come "in the order they joined", which settles the order (Q3 of the grill). Sorting in the repository keeps `GET /groups/{groupId}/members` and the settlement in one order.

The owner answered the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA with "where the story, the book or the repo's rules settle a question, follow them; everywhere else, take your own recommendation". The place of the sort is the grill's recommendation. A Firestore `OrderBy` beside the group filter was rejected because it needs a composite index and the repository ships none.
