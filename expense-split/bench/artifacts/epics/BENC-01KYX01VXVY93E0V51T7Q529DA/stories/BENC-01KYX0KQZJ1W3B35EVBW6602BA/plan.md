# Plan: Say who is owed and who owes

Story: BENC-01KYX0KQZJ1W3B35EVBW6602BA. Branch: `story/BENC-01KYX0KQZJ1W3B35EVBW6602BA`.

`GET /groups/{groupId}/settlement` answers one signed balance per member, worked out on each request from every bill of the group. Nothing new is stored.

## Decisions this plan follows

Each file holds the alternative it rejects. Paths start at the artifacts root.

| Decision | File |
| --- | --- |
| Bare array of `{memberId, amountCents}`, signed; a blank group id is a 404 | `products/expense_split/a-balance-is-one-signed-amount.md` |
| Leftover cents: the payer, then the others from the top of the list | `products/expense_split/leftover-cents-go-down-the-list-after-the-payer.md` |
| Read bills, then members; a bill with an unknown payer is a 500 | `products/expense_split/a-settlement-reads-bills-before-members.md` |
| A service and a controller of its own, the split a pure function | `products/expense_split/settlement-is-its-own-service.md` |
| No guard on `int64` totals or on the number of bills read | `products/expense_split/settlement-accepts-no-size-guard.md` |
| Members sorted by `createdAt`, then `id`, in Go | `services/expense_split/api/decisions/members-are-listed-in-join-order.md` |

`settlement.md` and U4 of the manual still state the rejected shape and leftover rule. Follow the story until step 6 corrects them.

## Behaviour

Every row is a test in the step named. S is the split function, V the service, C the controller, R the repository sort, I an integration test.

| # | Situation | Outcome | Proof |
| --- | --- | --- | --- |
| 1 | No group has the id | 404, `about:blank#not-found`, `group not found`, as `application/problem+json` | V C I |
| 2 | The id is blank | as 1, with no read of the store | V |
| 3 | Group with no member and no bill | 200, `[]` and never `null` | V C I |
| 4 | Members and no bill | 200, a 0 for every member | S I |
| 5 | Three members, one pays 9000 | 6000, -3000, -3000 | S I |
| 6 | Three members, one pays 100 | payer 66, others -33 | S I |
| 7 | Ana, Ben, Chloe; Ben pays 200 | Ana -67, Ben 133, Chloe -66 | S I |
| 8 | Same, the last member pays 200 | Ana -67, Ben -66, Chloe 133 | S |
| 9 | 1 cent, three members | payer 0, others 0 | S |
| 10 | One member pays any amount | 0 | S |
| 11 | Two bills with leftovers | leftovers are handed out bill by bill, not on the sum | S |
| 12 | A member joins after a bill | they share it; 9000 over four is 6750 and three times -2250 | S I |
| 13 | Another group has bills and members | none of them count | I |
| 14 | Order of the answer | the order of `GET /groups/{groupId}/members`, which is join order | S I |
| 15 | Two members with one `createdAt` | ordered by `id` | R |
| 16 | Someone joins and pays between the two reads | 200 and the balances add up to zero | V |
| 17 | A bill names a payer not in the list, also when the list is empty | error, 500, logged; no division by zero | S V C |
| 18 | The group, bill or member read fails | error, 500 with the generic detail, logged | V C |
| 19 | Any members and bills | the balances add up to zero | S, generated |

A settlement writes nothing, so asking twice gives the same answer. The one existing call that changes is `GET /groups/{groupId}/members`: same content, now in join order. Its current tests compare without order and stay green.

## Steps

Write each step's tests first and see them fail for the missing behaviour.

### 0. Branch

Create the code branch above, then run `ostler book branch` from the code repo to get the matching book branch and its root. The working tree already holds uncommitted farrier changes (`.gitignore`, `Makefile`, `.agents/`, `.claude/`, `.githooks/`). They are not part of this story: stage by path.

### 1. Contract

- `api/pkg/api/openapi.yaml`: add `/groups/{groupId}/settlement` with `get`, `operationId: GetSettlement`, the `groupId` path parameter, 200 as an array of `Balance`, and 404 as `Error`, in the form `ListMembers` has.
- Add the schema `Balance`, both fields required: `memberId` string, `amountCents` integer `int64`. Its description says that positive is owed to the member and negative is owed by them.
- Run `make generate` in `api/`. Never edit `*.gen.go` by hand. The embedded `api.Unimplemented` keeps the build green until step 5.

### 2. Repositories (row 15)

- `api/internal/io/db/member_repository.go`: `ListByGroup` sorts what it read by `CreatedAt`, then `ID`. Put the sort in a small unexported function and test it in `member_repository_test.go`, package `db`. Update the doc comment.
- `api/internal/io/db/expense_repository.go`: add `ListByGroup(ctx, groupID) ([]domain.Expense, error)`, filtered on `group_id`, with no order. Its comment says so, because the expense-list story will want newest first.

### 3. The split (rows 4 to 12, 14, 17, 19)

- `api/internal/core/domain/models.go`: add `Balance{MemberID string; AmountCents int64}`.
- `api/internal/core/services/settlement/split.go`: an unexported pure function from the ordered members and the bills to `([]domain.Balance, error)`. It returns one balance per member, in the order given, and a non-nil slice.
- For each bill: find the payer and return an error naming the bill if they are not in the list, before dividing. Credit the payer the amount. Debit everyone `amount / n`. Of the `amount % n` cents left, debit one from the payer and then one from each other member from the top of the list, skipping the payer.
- `split_test.go`, package `settlement`: a table for the rows above, with literal expected values. Row 19 uses a fixed seed over member counts, payers and amounts, and also checks that no two members' shares of a single bill differ by more than one cent.

### 4. The service (rows 1 to 3, 16 to 18)

- `api/internal/core/services/settlement/service.go`: `Service`, `NewService(groups, expenses, members, logger)` and `Settle(ctx, groupID) ([]domain.Balance, error)`.
- Ports declared here: `GroupRepository.Get`, `ExpenseRepository.ListByGroup`, `MemberRepository.ListByGroup`. Sentinel: `ErrGroupNotFound`.
- Order: blank id gives `ErrGroupNotFound`; look the group up and map `db.ErrNotFound`; read the bills; read the members; split. A comment on the two reads says why bills come first. Log failures as the member service does.
- Add the package and `SettlementService` to `api/.mockery.yaml`. Run `make generate-mocks` once the interface of step 5 exists.
- Row 16 uses a small in-memory store in the test, not mocks: after whichever of the two reads comes first, it adds a member and a bill they paid. Swap the reads once and see the test go red.

### 5. The controller and the wiring (rows 1, 3, 17, 18)

- `api/internal/app/controllers/settlement.go`: interface `SettlementService`, `SettlementController`, `GetSettlement`. Map `ErrGroupNotFound` to `exceptions.NotFound("group")` and anything else to `exceptions.ErrInternal.Wrap(err)`. Build the answer with `make(..., 0, len)` so that empty is `[]`. Check the raw body in the test, since decoding hides a `null`.
- `api/internal/app/server.go`: a field, a `NewServer` parameter and the `GetSettlement` method.
- `api/internal/app/container.go`: build the service from the existing repositories, then the controller, and pass it on.
- `api/internal/app/server_integration_test.go`: a new test function for every row marked I, through HTTP only. Row 14 adds enough members that random id order would almost surely differ from join order, and compares the member list and the settlement with the order of joining.

### 6. Pages and book

In the book root that step 0 printed, in the same change as the code:

- `services/expense_split/systems/expense-split/settlement.md`: the signed amount with no `owed` and no `groupId`, the leftover rule of the story, and the invariant that the amounts add up to zero.
- `services/expense_split/systems/expense-split/member.md`: `members` answers in the order they joined.
- `services/expense_split/systems/expense-split/manuals/expense-split.md`, U4: Ana owes 67 and Chloe owes 66.
- `services/expense_split/api/settlement.py`: an action and the `GetSettlement` endpoint, in the form of `members.py`. It reads `Expenses`, so remove `unread_expenses` from `model/groups.py` if the check says it no longer holds. The book is in its older form: stay in that form and do not move it.
- `services/expense_split/api/proving/scenarios.py`: U3, U4, U6 and U7. U2 and U5 need the expense list, which is story BENC-01KYX0D5FR0Z0FWH31XRVF3QT0.
- Point the settlement product pages at the new elements where the book's form allows it, then read what `ostler book stale` lists and stamp it.

## Done when

Run the independent commands side by side. Run one `ostler book run` at a time.

1. In `api/`: `go build ./...`, `golangci-lint run` and `go test ./...` pass. Lint and unit tests were clean before the work; the integration tests skipped.
2. Running `make generate` and `make generate-mocks` again changes no file.
3. The integration tests pass against a real emulator, started on a free port from the image and config in `services/expense_split/stack/services/store.yml.j2`:
   `FIRESTORE_EMULATOR_HOST=localhost:<port> go test -count=1 -v ./internal/app/...`
   The output holds no `SKIP`. Without that variable these tests skip and the suite still says ok, so that run proves nothing here. Remove the container afterwards.
4. `ostler book check services.expense_split.api --app <code repo>` reports 0 broken, `ostler book stale` exits 0, and `ostler book run services.expense_split.api` plays U3, U4, U6 and U7 green.
5. Each acceptance criterion of the story is matched to the named test that proves it.

Then set the story's status with `ostler set-status`. Landing and pushing wait for the owner's word.

## Outside this story

- `GET /groups/{groupId}/expenses`.
- A maximum on `amountCents`, and any stored or cached balance.
- The 400 that `GET /groups/{groupId}/members` gives for a blank id.
- `repo.id_prefix` in `agents.yml`. Without it `ostler backlog add` refuses the size limit as a Register item.
