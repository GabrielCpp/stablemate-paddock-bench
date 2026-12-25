story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-25
elements: GatherMembers, ListMembers, SettleGroup
status: settled

`MemberRepository.ListByGroup` sorts members by `createdAt` and then by `id`, for the member list and the settlement alike, and rejects both the order by document id it had before and a sort for the settlement only.

The question was what "the order the group lists its members" means in the story. The query in `api/internal/io/db/member_repository.go` asks for no order, and Firestore then answers by document id, a random UUID. `settlement.md` says balances come in the order members joined. One order for both keeps the leftover cents explainable from the list a friend sees.

The sort runs in Go after the read. An `orderBy` in the query is rejected because, with the filter on `group_id`, it needs a composite index and the repository deploys none.

Decided by Q3 of the grill of the story: the grill recommended it and the owner accepted. The place of the sort is the grill's own recommendation, under the same answer.

At stake: the order decides who pays a leftover cent, and `GET /groups/{groupId}/members` changes its order with this story.
