# Manual QA: Say who is owed and who owes

Story `BENC-01KYX0KQZJ1W3B35EVBW6602BA`, `GET /groups/{groupId}/settlement`. DEV is the local stack only.

## Fixed context

- Code repository: `expense-split`, on branch `story/BENC-01KYX0KQZJ1W3B35EVBW6602BA`.
- Stack: the API and a Firestore emulator, in their own copy named `qa-settlement`. No login is needed.
- Tools: `ostler`, `docker`, `curl`, `jq`.
- The story has no screen and publishes no event, so there is no video, screenshot or collector.

## Rules of the run

- Run every step in the same terminal, in order. Later steps use the group and members of earlier ones.
- Steps 1, 2 and 4 are critical: stop and go to step 10 if one fails.
- After any other failure, note it and go on.
- Each verdict command prints `PASS` or `FAIL` and saves it. A criterion passes when all its verdicts say `PASS`.
- To run again, start from step 1. It removes the evidence of the run before.

## 1) Set the context

Run from the root of the code repository.

```bash
export STORY_DIR="$(cd ../artifacts && pwd)/epics/BENC-01KYX01VXVY93E0V51T7Q529DA/stories/BENC-01KYX0KQZJ1W3B35EVBW6602BA"
export QA_DIR="$STORY_DIR/qa"
export COPY=qa-settlement
ls "$STORY_DIR/story.md"
rm -rf "${QA_DIR:?}"
mkdir -p "$QA_DIR/setup" "$QA_DIR/ac1-balance-per-member" "$QA_DIR/ac2-adds-up-to-zero" "$QA_DIR/ac3-leftover-cents" "$QA_DIR/ac4-no-expense" "$QA_DIR/ac5-no-member" "$QA_DIR/ac6-unknown-group"
```

Save evidence:

```bash
git log -1 --format="%H %D" | tee "$QA_DIR/setup/commit.txt"
```

Verdict: the line names `story/BENC-01KYX0KQZJ1W3B35EVBW6602BA`.

## 2) Start the stack

```bash
ostler env up expense_split:api --copy "$COPY" --fresh --wait 240 | tee "$QA_DIR/setup/stack-up.txt"
export BASE_URL="$(ostler env address api --copy "$COPY")"
```

Create the group. Save evidence:

```bash
curl -sS -X POST "$BASE_URL/groups" -H 'Content-Type: application/json' -d '{"name":"QA Lake weekend"}' | tee "$QA_DIR/setup/group.json"
export GROUP_ID="$(jq -r .id "$QA_DIR/setup/group.json")"
echo "group: $GROUP_ID"
```

Verdict: `stack-up.txt` says `qa-settlement is up`, and the last line shows a group id, neither empty nor `null`.

## 3) AC5: a group with no member

The group from step 2 has no member yet.

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/$GROUP_ID/settlement" | tee "$QA_DIR/ac5-no-member/settlement.http"
curl -sS "$BASE_URL/groups/$GROUP_ID/settlement" -o "$QA_DIR/ac5-no-member/settlement.json" -w '%{http_code}\n' | tee "$QA_DIR/ac5-no-member/settlement.status"
```

Verdict: `200` and `[]`.

```bash
{ grep -qx 200 "$QA_DIR/ac5-no-member/settlement.status" && jq -e '. == []' "$QA_DIR/ac5-no-member/settlement.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac5-no-member/settlement.verdict"
```

## 4) Add three members

Ana joins first, then Ben, then Chloe.

```bash
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/members" -H 'Content-Type: application/json' -d '{"name":"Ana"}' | tee "$QA_DIR/setup/member-ana.json"
export ANA_ID="$(jq -r .id "$QA_DIR/setup/member-ana.json")"
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/members" -H 'Content-Type: application/json' -d '{"name":"Ben"}' | tee "$QA_DIR/setup/member-ben.json"
export BEN_ID="$(jq -r .id "$QA_DIR/setup/member-ben.json")"
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/members" -H 'Content-Type: application/json' -d '{"name":"Chloe"}' | tee "$QA_DIR/setup/member-chloe.json"
export CHLOE_ID="$(jq -r .id "$QA_DIR/setup/member-chloe.json")"
echo "ana: $ANA_ID ben: $BEN_ID chloe: $CHLOE_ID"
```

Verdict: the last line shows three different ids, none empty or `null`.

## 5) AC4: members and no expense

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/$GROUP_ID/settlement" | tee "$QA_DIR/ac4-no-expense/settlement.http"
curl -sS "$BASE_URL/groups/$GROUP_ID/settlement" -o "$QA_DIR/ac4-no-expense/settlement.json" -w '%{http_code}\n' | tee "$QA_DIR/ac4-no-expense/settlement.status"
```

Verdict: `200`, with 0 for Ana, Ben and Chloe.

```bash
{ grep -qx 200 "$QA_DIR/ac4-no-expense/settlement.status" && jq -e --arg ana "$ANA_ID" --arg ben "$BEN_ID" --arg chloe "$CHLOE_ID" '. == [{memberId: $ana, amountCents: 0}, {memberId: $ben, amountCents: 0}, {memberId: $chloe, amountCents: 0}]' "$QA_DIR/ac4-no-expense/settlement.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac4-no-expense/settlement.verdict"
```

## 6) AC3: leftover cents

Ana pays 100 cents.

```bash
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$ANA_ID\",\"amountCents\":100,\"description\":\"QA coffee\"}" | tee "$QA_DIR/ac3-leftover-cents/expense-ana-100.json"
```

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/$GROUP_ID/settlement" | tee "$QA_DIR/ac3-leftover-cents/one-left.http"
curl -sS "$BASE_URL/groups/$GROUP_ID/settlement" -o "$QA_DIR/ac3-leftover-cents/one-left.json" -w '%{http_code}\n' | tee "$QA_DIR/ac3-leftover-cents/one-left.status"
```

Verdict: `200`, with Ana at 66, Ben at -33 and Chloe at -33.

```bash
{ grep -qx 200 "$QA_DIR/ac3-leftover-cents/one-left.status" && jq -e --arg ana "$ANA_ID" --arg ben "$BEN_ID" --arg chloe "$CHLOE_ID" '. == [{memberId: $ana, amountCents: 66}, {memberId: $ben, amountCents: -33}, {memberId: $chloe, amountCents: -33}]' "$QA_DIR/ac3-leftover-cents/one-left.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac3-leftover-cents/one-left.verdict"
```

Ben then pays 200 cents. Two cents are left over: Ben takes the first and Ana, first in the list, the second.

```bash
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$BEN_ID\",\"amountCents\":200,\"description\":\"QA fuel\"}" | tee "$QA_DIR/ac3-leftover-cents/expense-ben-200.json"
```

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/$GROUP_ID/settlement" | tee "$QA_DIR/ac3-leftover-cents/two-left.http"
curl -sS "$BASE_URL/groups/$GROUP_ID/settlement" -o "$QA_DIR/ac3-leftover-cents/two-left.json" -w '%{http_code}\n' | tee "$QA_DIR/ac3-leftover-cents/two-left.status"
```

Verdict: `200`, with Ana at -1, Ben at 100 and Chloe at -99.

```bash
{ grep -qx 200 "$QA_DIR/ac3-leftover-cents/two-left.status" && jq -e --arg ana "$ANA_ID" --arg ben "$BEN_ID" --arg chloe "$CHLOE_ID" '. == [{memberId: $ana, amountCents: -1}, {memberId: $ben, amountCents: 100}, {memberId: $chloe, amountCents: -99}]' "$QA_DIR/ac3-leftover-cents/two-left.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac3-leftover-cents/two-left.verdict"
```

## 7) AC1: one signed balance for every member

Dan joins late, so he shares both expenses.

```bash
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/members" -H 'Content-Type: application/json' -d '{"name":"Dan"}' | tee "$QA_DIR/ac1-balance-per-member/member-dan.json"
export DAN_ID="$(jq -r .id "$QA_DIR/ac1-balance-per-member/member-dan.json")"
curl -sS "$BASE_URL/groups/$GROUP_ID/members" | tee "$QA_DIR/ac1-balance-per-member/members.json"
```

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/$GROUP_ID/settlement" | tee "$QA_DIR/ac1-balance-per-member/settlement.http"
curl -sS "$BASE_URL/groups/$GROUP_ID/settlement" -o "$QA_DIR/ac1-balance-per-member/settlement.json" -w '%{http_code}\n' | tee "$QA_DIR/ac1-balance-per-member/settlement.status"
```

Verdict: `200`, with four entries: Ana at 25, Ben at 125, Chloe at -75 and Dan at -75. Ana and Ben are owed money, Chloe and Dan owe it.

```bash
{ grep -qx 200 "$QA_DIR/ac1-balance-per-member/settlement.status" && jq -e --arg ana "$ANA_ID" --arg ben "$BEN_ID" --arg chloe "$CHLOE_ID" --arg dan "$DAN_ID" '. == [{memberId: $ana, amountCents: 25}, {memberId: $ben, amountCents: 125}, {memberId: $chloe, amountCents: -75}, {memberId: $dan, amountCents: -75}]' "$QA_DIR/ac1-balance-per-member/settlement.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac1-balance-per-member/settlement.verdict"
```

Compare the ids with the member list:

```bash
{ jq -e --slurpfile members "$QA_DIR/ac1-balance-per-member/members.json" 'map(.memberId) == ($members[0] | map(.id))' "$QA_DIR/ac1-balance-per-member/settlement.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac1-balance-per-member/ids.verdict"
```

## 8) AC2: the amounts add up to zero

Chloe pays 3 cents, fewer than there are members.

```bash
curl -sS -X POST "$BASE_URL/groups/$GROUP_ID/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$CHLOE_ID\",\"amountCents\":3,\"description\":\"QA sweets\"}" | tee "$QA_DIR/ac2-adds-up-to-zero/expense-chloe-3.json"
```

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/$GROUP_ID/settlement" | tee "$QA_DIR/ac2-adds-up-to-zero/settlement.http"
curl -sS "$BASE_URL/groups/$GROUP_ID/settlement" -o "$QA_DIR/ac2-adds-up-to-zero/settlement.json" -w '%{http_code}\n' | tee "$QA_DIR/ac2-adds-up-to-zero/settlement.status"
```

Verdict: `200`, with four amounts that are not all 0 and add up to 0.

```bash
{ grep -qx 200 "$QA_DIR/ac2-adds-up-to-zero/settlement.status" && jq -e 'length == 4 and (map(.amountCents) | add) == 0 and any(.amountCents != 0)' "$QA_DIR/ac2-adds-up-to-zero/settlement.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac2-adds-up-to-zero/settlement.verdict"
```

Check the sum of every earlier answer that has members:

```bash
{ jq -es 'length == 4 and all((map(.amountCents) | add) == 0)' "$QA_DIR/ac4-no-expense/settlement.json" "$QA_DIR/ac3-leftover-cents/one-left.json" "$QA_DIR/ac3-leftover-cents/two-left.json" "$QA_DIR/ac1-balance-per-member/settlement.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac2-adds-up-to-zero/earlier-answers.verdict"
```

## 9) AC6: a group that does not exist

Ask for the settlement, then make two existing calls with the same unknown id.

Save evidence:

```bash
curl -sS -i "$BASE_URL/groups/00000000-0000-0000-0000-000000000000/settlement" | tee "$QA_DIR/ac6-unknown-group/settlement.http"
curl -sS "$BASE_URL/groups/00000000-0000-0000-0000-000000000000/settlement" -o "$QA_DIR/ac6-unknown-group/settlement.json" -w '%{http_code} %{content_type}\n' | tee "$QA_DIR/ac6-unknown-group/settlement.status"
curl -sS -i "$BASE_URL/groups/00000000-0000-0000-0000-000000000000" | tee "$QA_DIR/ac6-unknown-group/group.http"
curl -sS "$BASE_URL/groups/00000000-0000-0000-0000-000000000000" -o "$QA_DIR/ac6-unknown-group/group.json" -w '%{http_code} %{content_type}\n' | tee "$QA_DIR/ac6-unknown-group/group.status"
curl -sS -i "$BASE_URL/groups/00000000-0000-0000-0000-000000000000/members" | tee "$QA_DIR/ac6-unknown-group/members.http"
curl -sS "$BASE_URL/groups/00000000-0000-0000-0000-000000000000/members" -o "$QA_DIR/ac6-unknown-group/members.json" -w '%{http_code} %{content_type}\n' | tee "$QA_DIR/ac6-unknown-group/members.status"
```

Verdict: all three answer `404 application/problem+json` with the same body, whose detail is `group not found`.

```bash
{ grep -qx '404 application/problem+json' "$QA_DIR/ac6-unknown-group/settlement.status" && cmp "$QA_DIR/ac6-unknown-group/settlement.status" "$QA_DIR/ac6-unknown-group/group.status" && cmp "$QA_DIR/ac6-unknown-group/settlement.status" "$QA_DIR/ac6-unknown-group/members.status" && jq -es 'length == 3 and (unique | length) == 1 and .[0].status == 404 and .[0].detail == "group not found"' "$QA_DIR/ac6-unknown-group/settlement.json" "$QA_DIR/ac6-unknown-group/group.json" "$QA_DIR/ac6-unknown-group/members.json" >/dev/null && echo PASS || echo FAIL; } | tee "$QA_DIR/ac6-unknown-group/settlement.verdict"
```

## 10) Collect the verdicts and clean up

Always run this step, also after a failure.

```bash
(cd "$QA_DIR" && grep . ac*/*.verdict) | tee "$QA_DIR/summary.txt"
ostler env down "$COPY" | tee "$QA_DIR/setup/stack-down.txt"
docker ps --filter "name=expense-split-$COPY" --format '{{.Names}}' | tee "$QA_DIR/setup/containers-left.txt"
(cd "$QA_DIR" && find . -type f | sort)
```

Verdict: `summary.txt` has 9 lines, all `PASS`, and `containers-left.txt` is empty. The last command lists exactly the files of the manifest below. Taking the copy down deletes its data, so there is no record to remove by hand.

## Evidence manifest

All paths are under `$QA_DIR`. Each `.http` file is the full answer with its headers, each `.json` its body, each `.status` its status code, and each `.verdict` the `PASS` or `FAIL` of that check.

Setup and result

- `setup/commit.txt`: the commit under test.
- `setup/stack-up.txt`: the stack started.
- `setup/group.json`: the group used by steps 3 to 8.
- `setup/member-ana.json`, `setup/member-ben.json`, `setup/member-chloe.json`: the three first members and their ids.
- `setup/stack-down.txt`, `setup/containers-left.txt`: the stack was removed.
- `summary.txt`: every verdict of the run.

AC1, one signed balance for every member

- `ac1-balance-per-member/member-dan.json`: the member who joined late.
- `ac1-balance-per-member/members.json`: the members the group has.
- `ac1-balance-per-member/settlement.http`, `settlement.json`, `settlement.status`, `settlement.verdict`: `200`, with the right signed amount for each of the four.
- `ac1-balance-per-member/ids.verdict`: the ids are exactly those of the member list.

AC2, the amounts add up to zero

- `ac2-adds-up-to-zero/expense-chloe-3.json`: the expense of 3 cents.
- `ac2-adds-up-to-zero/settlement.http`, `settlement.json`, `settlement.status`, `settlement.verdict`: the sum is 0 after three uneven expenses.
- `ac2-adds-up-to-zero/earlier-answers.verdict`: the sum is 0 in the four earlier answers.

AC3, leftover cents

- `ac3-leftover-cents/expense-ana-100.json`, `expense-ben-200.json`: the two expenses.
- `ac3-leftover-cents/one-left.http`, `one-left.json`, `one-left.status`, `one-left.verdict`: the payer takes the only leftover cent, 66, -33 and -33.
- `ac3-leftover-cents/two-left.http`, `two-left.json`, `two-left.status`, `two-left.verdict`: the second leftover cent goes to the first other member in the list.

AC4, members and no expense

- `ac4-no-expense/settlement.http`, `settlement.json`, `settlement.status`, `settlement.verdict`: `200`, with a zero for each member.

AC5, no member

- `ac5-no-member/settlement.http`, `settlement.json`, `settlement.status`, `settlement.verdict`: `200`, with an empty list.

AC6, a group that does not exist

- `ac6-unknown-group/settlement.http`, `settlement.json`, `settlement.status`: `404` in the problem shape.
- `ac6-unknown-group/group.http`, `group.json`, `group.status`: the same answer from `GET /groups/{id}`.
- `ac6-unknown-group/members.http`, `members.json`, `members.status`: the same answer from `GET /groups/{groupId}/members`.
- `ac6-unknown-group/settlement.verdict`: the three answers match.
