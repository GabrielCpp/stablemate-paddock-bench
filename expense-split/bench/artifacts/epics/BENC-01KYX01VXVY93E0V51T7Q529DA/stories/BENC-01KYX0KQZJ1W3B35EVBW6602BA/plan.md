# Plan: Say who is owed and who owes

Story: `BENC-01KYX0KQZJ1W3B35EVBW6602BA` ([story.md](story.md)). Code paths are relative to the
code repository, and book paths to `services/expense_split/` in the artifacts repository.

## Outcome

`GET /groups/{groupId}/settlement` answers `200` with one signed balance per member, in the order
they joined. The balances of a group add up to zero. Nothing is stored: each request works the
answer out from the expenses and members of that moment.

```json
[
  { "memberId": "91ab...", "amountCents": 66 },
  { "memberId": "a07c...", "amountCents": -33 },
  { "memberId": "c5e1...", "amountCents": -33 }
]
```

## Decisions this plan follows

| Decision | File |
| --- | --- |
| A balance is one signed amount, with no `owed` flag and no `groupId` | `products/expense_split/a-balance-is-one-signed-amount.md` |
| Leftover cents go to the payer, then down the list from its top | `products/expense_split/leftover-cents-go-to-the-payer-then-down-the-list.md` |
| Expenses are read before members, with no transaction | `products/expense_split/a-settlement-reads-expenses-before-members.md` |
| The settlement is its own service and controller | `products/expense_split/settlement-is-its-own-service.md` |
| Members are listed by `CreatedAt`, then id, sorted in the repository | `services/expense_split/api/decisions/members-are-listed-in-the-order-they-joined.md` |

The first two follow the story where `systems/expense-split/settlement.md` and U4 of the manual say
otherwise. Step 6 corrects those pages.

## Every case, decided

The endpoint writes nothing, so in every row the group, its members and its expenses stay unchanged.

| # | Situation | Answer | Proven by |
| --- | --- | --- | --- |
| C1 | Members, no expense | `200`, 0 for every member | unit, integration |
| C2 | No member | `200`, body `[]` and not `null` | unit, controller, integration |
| C3 | Unknown group | `404` problem, "group not found" | unit, controller, integration |
| C4 | Even split: 9000 by the first of 3 | 6000, -3000, -3000 | unit, book U3 |
| C5 | One leftover cent: 100 by the first of 3 | 66, -33, -33 | unit, integration |
| C6 | Two leftover cents, payer second: 200 by the 2nd of 3 | -67, 133, -66 | unit, integration, book U4 |
| C7 | Fewer cents than members: 2 by the 3rd of 4 | -1, 0, 1, 0 | unit |
| C8 | One member who pays 500 | 0 | unit |
| C9 | Several expenses: 100 by the 1st of 3, twice | 132, -66, -66 | unit |
| C10 | A member joins after the bills: 9000 by the 1st, then a 4th joins | 6750, then -2250 three times | integration, book U7 |
| C11 | Expenses of another group exist | They change nothing | integration |
| C12 | An expense whose payer is not in the member list | `500`, logged, no balances | unit, controller |
| C13 | The store fails on any of the three reads | `500`, logged | unit, controller |

C9 tells rounding per expense from rounding the total: splitting 200 once would give 133, -67, -66.
C6 is the case that tells the chosen leftover rule from the rejected one (-66, 133, -67).

An empty `groupId` is refused with `400` by the generated wrapper, as on the other routes.

## Steps

Work on branch `story/BENC-01KYX0KQZJ1W3B35EVBW6602BA`, which `ostler path branch` names. Each step
builds and passes its tests before the next one starts. Write each test first and see it fail.

### 1. The contract

- `api/pkg/api/openapi.yaml`: add `/groups/{groupId}/settlement` with `get`, `operationId:
  GetSettlement`. `200` is an array of `Balance`, `404` is `Error`. Add the schema `Balance`:
  `memberId` (string) and `amountCents` (integer, int64), both required. Its description says
  that a positive amount is owed to the member and a negative one is owed by them.
- Run `make generate` in `api/`. It rewrites `types.gen.go` and `server.gen.go`. The embedded
  `api.Unimplemented` answers `501` until step 5, so the build stays green.

### 2. The split

- `api/internal/core/domain/models.go`: add `Balance{MemberID string; AmountCents int64}`.
- `api/internal/core/services/settlement/split.go`: an unexported pure function that takes the
  members in list order and the expenses, and returns the balances in that same order, or an
  error when a payer is not among the members.
  1. Start every member at 0.
  2. For each expense, refuse an unknown payer. Do this before dividing, so an expense in a group
     with no member is refused and never divides by zero.
  3. Work out the share (`amount / n`) and the leftover (`amount % n`). Credit the payer with the
     amount and take the share from every member.
  4. Take one leftover cent from the payer, then one from each other member from the top of the
     list, until none is left.
- Integers only. The result is a non-nil slice.
- Tests: a table for C1, C2, C4 to C9 and C12 that checks each balance and that the sum is zero.
  The test file sits inside the package, since the function is unexported.

### 3. The reads

- `api/internal/io/db/expense_repository.go`: add `ListByGroup(ctx, groupID)`, filtered on
  `group_id` as the member one is. It needs no order, since the split of one expense does not
  depend on another.
- `api/internal/io/db/member_repository.go`: `ListByGroup` sorts what it read by `CreatedAt`, then
  by `ID`. Sort in memory: a Firestore `OrderBy` beside the filter needs a composite index, which
  the repository does not ship.
- This also puts `GET /groups/{groupId}/members` in join order. Its answer is otherwise the same.

### 4. The service

- `api/internal/core/services/settlement/service.go`: `Service.Settle(ctx, groupID) ([]domain.Balance, error)`
  with three ports declared there: `GroupRepository.Get`, `ExpenseRepository.ListByGroup` and
  `MemberRepository.ListByGroup`.
- Order: the group, then the expenses, then the members, then the split. A comment says why the
  expenses come first.
- Errors: `ErrGroupNotFound` for `db.ErrNotFound`. `ErrPayerNotMember` for C12, logged with the
  group and expense ids. Any other error is logged and returned, as the expense service does.
- `api/.mockery.yaml`: add the package with its three interfaces, then generate the mocks (see
  Commands).
- Tests with mocks: C1, C2, C3, C12, C13 once per read, and one that fails when the members are
  read before the expenses.

### 5. The endpoint

- `api/internal/app/controllers/settlement.go`: `SettlementController.GetSettlement`, with a
  `SettlementService` interface declared there. `ErrGroupNotFound` becomes
  `exceptions.NotFound("group")`, and everything else `exceptions.ErrInternal.Wrap(err)`. Build the
  body with `make([]api.Balance, 0, n)`, so an empty group is `[]`.
- `api/.mockery.yaml`: add `SettlementService`, then generate the mocks.
- `api/internal/app/server.go` and `container.go`: add the controller to `Server`, `NewServer` and
  `Container`, and wire it to the existing repositories.
- Controller tests: a `200` that keeps the order and the signs, C2 on the raw body, C3 on the
  problem shape, and `500` with no internal detail in the body.
- `api/internal/app/server_integration_test.go`: a settlement test for C1 to C3, C5, C6, C10 and
  C11, and a member-list test that adds six members and reads them in join order. With random ids,
  six members come back sorted by chance once in 720 runs, so the missing sort shows.

### 6. The book and the pages

Run `ostler book branch` first. It opens the book branch of the code branch.

- `api/model/groups.py`: add the record `Balance`. Remove `unread_expenses`, or reword it if `check`
  still asks for it: its reason, "No call reads a recorded expense back yet", stops being true.
- `api/settlement.py`: the action that settles a group and the endpoint `GetSettlement`, with
  `NotFound` and `Failed`. It reads all three collections.
- `api/proving/scenarios.py`: scenarios for U3, U4 and U7, with each step worded as the manual
  words it.
- `systems/expense-split/settlement.md`: the signed amount in Feature and Contract, without
  `groupId` and `owed`, and the leftover rule of the story.
- `systems/expense-split/manuals/expense-split.md`, U4: Ana owes 67 and Chloe owes 66. U3 and U7
  keep their figures.
- `systems/expense-split/member.md`: `members` lists in the order they joined, not "in no set order".
- Stamp the new and changed elements once `check` and `run` pass.

## Commands

| What | Command, from `api/` unless it says otherwise |
| --- | --- |
| Generate the server | `make generate` |
| Generate the mocks | `GOTOOLCHAIN=go1.25.0 make generate-mocks` |
| Unit tests and lint | `make test` and `make lint`, from the repository root |
| Integration tests | `FIRESTORE_EMULATOR_HOST=localhost:<port> go test -count=1 ./internal/app/ -run Integration -v` |
| Book | `ostler book check services.expense_split.api --app <code root>`, then `ostler book run services.expense_split.api` |

- **Mocks:** a plain `make generate-mocks` fails with the Go 1.27.5 installed here (`package
  "context" without types was imported`). With Go 1.25.0, the version in `go.mod`, it reproduces the
  committed mocks exactly.
- **Emulator:** the integration tests skip without `FIRESTORE_EMULATOR_HOST`, and a skip is not a
  pass. Start `andreysenov/firebase-tools:latest` with the command in `stack/services/store.yml.j2`.
  The image is on this machine, and the three existing integration tests pass against it.

## Done when

- Every row C1 to C13 has a passing test that was seen to fail first.
- `make test` and `make lint` pass, and the integration tests ran with none skipped.
- Generating the server and the mocks again leaves no diff.
- `ostler book check` reports 0 broken, and `ostler book run` is green with U3, U4 and U7 played.
- A `curl` of the built server returns the 66 / -33 / -33 of the story.

## Risks

- **The member list changes order.** Clients of `GET /groups/{groupId}/members` see join order. The
  old order was that of random ids, so nothing can have relied on it meaningfully.
- **Equal join times.** Firestore keeps microseconds. Two members with the same time are ordered by
  id, which is stable though not join order.
- **Large groups.** Each request reads every expense of the group. The story sets no limit, and this
  plan adds none.
- **Overflow, refused.** `amountCents` has no upper limit, so absurd amounts could overflow a balance.
  This plan first accepted that; the code review did not. A group whose expenses add up to more than
  an int64 now gets a 500 in place of wrong balances.

## Out of scope

- `GET /groups/{groupId}/expenses`, which the manual names and the API does not have. U2 and U5 stay
  without a scenario because of it.
- A cap on `amountCents`, removing members, recording repayments, and saying who pays whom.
