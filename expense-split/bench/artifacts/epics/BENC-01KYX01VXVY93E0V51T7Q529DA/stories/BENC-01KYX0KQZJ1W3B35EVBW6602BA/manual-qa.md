# Manual QA: say who is owed and who owes

Story `BENC-01KYX0KQZJ1W3B35EVBW6602BA`, `GET /groups/{groupId}/settlement`. DEV only: the local stack.

## Fixed context

- Branch: `story/BENC-01KYX0KQZJ1W3B35EVBW6602BA`, in the code repo
- Stack: `expense_split`, in its own copy `qa-settlement` (the API and a Firestore emulator)
- Tools: `ostler`, `docker`, `curl`, `jq`
- Members join in this order: Ana, Ben, Chloe
- Amounts are whole cents. Positive is owed to the member, negative is owed by them.
- The story has no screen and publishes no event, so there is no video and no collector.

## Execution order

- Run every step in one terminal, from the root of the code repo.
- Steps 1 and 2 are critical. If either fails, go to step 10 and report BLOCKED.
- Steps 3 to 9 each create their own group. If one fails, note it and go on with the next.
- Always run step 10.
- A step is PASS only when every line of its `verdict.txt` is `true`. An empty or missing `verdict.txt` is FAIL.

## 1) Set the evidence folders

```bash
STORY_DIR="$(cd ../artifacts && pwd)/epics/BENC-01KYX01VXVY93E0V51T7Q529DA/stories/BENC-01KYX0KQZJ1W3B35EVBW6602BA"
QA_DIR="$STORY_DIR/qa"
mkdir -p "$QA_DIR"/{setup,ac1-signed-balances,ac2-zero-sum,ac3-leftover-cents,ac4-no-expense,ac5-no-member,ac6-unknown-group}
git branch --show-current | tee "$QA_DIR/setup/build.txt"
git log -1 --format='%H %s' | tee -a "$QA_DIR/setup/build.txt"
git status --porcelain -- api | tee -a "$QA_DIR/setup/build.txt"
```

PASS: the branch is `story/BENC-01KYX0KQZJ1W3B35EVBW6602BA`, and no changed file under `api` is listed.

## 2) Start the stack

```bash
ostler env up expense_split --copy qa-settlement --fresh --wait 120 2>&1 | tee "$QA_DIR/setup/stack-up.txt"
API="$(ostler env address api --copy qa-settlement)"
curl -sS -X POST "$API/groups" -H 'Content-Type: application/json' -d '{"name":"QA smoke"}' \
  -w '\nHTTP %{http_code}\n' | tee "$QA_DIR/setup/smoke.txt"
```

PASS: `stack-up.txt` says `qa-settlement is up`, and `smoke.txt` ends with `HTTP 201`.

## 3) AC1: signed balances for every member

Ana pays 9000 cents. Ana is owed 6000, Ben and Chloe owe 3000 each.

```bash
OUT="$QA_DIR/ac1-signed-balances"
G=$(curl -sS "$API/groups" -H 'Content-Type: application/json' -d '{"name":"QA AC1"}' | jq -r .id)
ANA=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Ana"}' | jq -r .id)
BEN=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Ben"}' | jq -r .id)
CHLOE=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Chloe"}' | jq -r .id)
curl -sS "$API/groups/$G/members" > "$OUT/members.json"
curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' \
  -d "{\"payerId\":\"$ANA\",\"amountCents\":9000,\"description\":\"Dinner\"}" > "$OUT/expense.json"
curl -sS "$API/groups/$G/settlement" -o "$OUT/settlement.json" -w '%{http_code}\n' > "$OUT/status.txt"
```

Verdict:

```bash
{ jq '. == 200' "$OUT/status.txt"
  jq --arg a "$ANA" --arg b "$BEN" --arg c "$CHLOE" \
    '. == [{memberId:$a,amountCents:6000},{memberId:$b,amountCents:-3000},{memberId:$c,amountCents:-3000}]' "$OUT/settlement.json"
} | tee "$OUT/verdict.txt"
```

PASS: two lines, both `true`.

## 4) AC1: a late joiner shares the earlier bill

Uses the group of step 3. Dan joins after the dinner. Ana is owed 6750, the three others owe 2250 each.

```bash
OUT="$QA_DIR/ac1-signed-balances"
DAN=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Dan"}' | jq -r .id)
curl -sS "$API/groups/$G/settlement" > "$OUT/late-joiner-settlement.json"
```

Verdict:

```bash
jq --arg a "$ANA" --arg b "$BEN" --arg c "$CHLOE" --arg d "$DAN" \
  '. == [{memberId:$a,amountCents:6750},{memberId:$b,amountCents:-2250},{memberId:$c,amountCents:-2250},{memberId:$d,amountCents:-2250}]' \
  "$OUT/late-joiner-settlement.json" | tee "$OUT/late-joiner-verdict.txt"
```

PASS: one line, `true`.

## 5) AC2: the amounts add up to zero

Three uneven bills by three payers, then the highest amount allowed. One cent above it is refused and changes nothing.

Expected shares, as Ana, Ben, Chloe:

- 1001 paid by Ana: 334, 334, 333
- 777 paid by Ben: 259, 259, 259
- 50 paid by Chloe: 17, 16, 17
- Paid less shares: 391, 168, -559

```bash
OUT="$QA_DIR/ac2-zero-sum"
G=$(curl -sS "$API/groups" -H 'Content-Type: application/json' -d '{"name":"QA AC2"}' | jq -r .id)
ANA=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Ana"}' | jq -r .id)
BEN=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Ben"}' | jq -r .id)
CHLOE=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Chloe"}' | jq -r .id)
curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$ANA\",\"amountCents\":1001,\"description\":\"Fuel\"}" > "$OUT/expense-ana.json"
curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$BEN\",\"amountCents\":777,\"description\":\"Snacks\"}" > "$OUT/expense-ben.json"
curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$CHLOE\",\"amountCents\":50,\"description\":\"Parking\"}" > "$OUT/expense-chloe.json"
curl -sS "$API/groups/$G/settlement" > "$OUT/settlement.json"
curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$ANA\",\"amountCents\":1000000000000,\"description\":\"Highest\"}" > "$OUT/expense-highest.json"
curl -sS "$API/groups/$G/settlement" > "$OUT/settlement-highest.json"
curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' -d "{\"payerId\":\"$ANA\",\"amountCents\":1000000000001,\"description\":\"Too high\"}" > "$OUT/expense-refused.json"
curl -sS "$API/groups/$G/settlement" > "$OUT/settlement-after-refusal.json"
```

Verdict:

```bash
{ jq --arg a "$ANA" --arg b "$BEN" --arg c "$CHLOE" \
    '. == [{memberId:$a,amountCents:391},{memberId:$b,amountCents:168},{memberId:$c,amountCents:-559}]' "$OUT/settlement.json"
  jq 'length == 3 and (map(.amountCents) | add) == 0' "$OUT/settlement.json"
  jq 'length == 3 and .[0].amountCents > 0 and (map(.amountCents) | add) == 0' "$OUT/settlement-highest.json"
  jq '.status == 400' "$OUT/expense-refused.json"
  jq -n --slurpfile x "$OUT/settlement-highest.json" --slurpfile y "$OUT/settlement-after-refusal.json" '$x == $y'
} | tee "$OUT/verdict.txt"
```

PASS: five lines, all `true`.

## 6) AC3: leftover cents go to the payer, then down the list

First group: Ben pays 100 cents, one cent is left over, Ben takes it. Second group: Ben pays 200 cents, two are left over, Ben takes the first and Ana the second.

```bash
OUT="$QA_DIR/ac3-leftover-cents"
for CENTS in 100 200; do
  G=$(curl -sS "$API/groups" -H 'Content-Type: application/json' -d "{\"name\":\"QA AC3 $CENTS\"}" | jq -r .id)
  for NAME in Ana Ben Chloe; do
    curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d "{\"name\":\"$NAME\"}" > "$OUT/$CENTS-$NAME.json"
  done
  curl -sS "$API/groups/$G/expenses" -H 'Content-Type: application/json' \
    -d "{\"payerId\":\"$(jq -r .id "$OUT/$CENTS-Ben.json")\",\"amountCents\":$CENTS,\"description\":\"Coffee\"}" > "$OUT/$CENTS-expense.json"
  curl -sS "$API/groups/$G/settlement" > "$OUT/$CENTS-settlement.json"
done
```

Verdict:

```bash
{ jq --slurpfile a "$OUT/100-Ana.json" --slurpfile b "$OUT/100-Ben.json" --slurpfile c "$OUT/100-Chloe.json" \
    '. == [{memberId:$a[0].id,amountCents:-33},{memberId:$b[0].id,amountCents:66},{memberId:$c[0].id,amountCents:-33}]' "$OUT/100-settlement.json"
  jq --slurpfile a "$OUT/200-Ana.json" --slurpfile b "$OUT/200-Ben.json" --slurpfile c "$OUT/200-Chloe.json" \
    '. == [{memberId:$a[0].id,amountCents:-67},{memberId:$b[0].id,amountCents:133},{memberId:$c[0].id,amountCents:-66}]' "$OUT/200-settlement.json"
} | tee "$OUT/verdict.txt"
```

PASS: two lines, both `true`.

## 7) AC4: members and no expense

```bash
OUT="$QA_DIR/ac4-no-expense"
G=$(curl -sS "$API/groups" -H 'Content-Type: application/json' -d '{"name":"QA AC4"}' | jq -r .id)
ANA=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Ana"}' | jq -r .id)
BEN=$(curl -sS "$API/groups/$G/members" -H 'Content-Type: application/json' -d '{"name":"Ben"}' | jq -r .id)
curl -sS "$API/groups/$G/settlement" -o "$OUT/settlement.json" -w '%{http_code}\n' > "$OUT/status.txt"
```

Verdict:

```bash
{ jq '. == 200' "$OUT/status.txt"
  jq --arg a "$ANA" --arg b "$BEN" '. == [{memberId:$a,amountCents:0},{memberId:$b,amountCents:0}]' "$OUT/settlement.json"
} | tee "$OUT/verdict.txt"
```

PASS: two lines, both `true`.

## 8) AC5: no member

```bash
OUT="$QA_DIR/ac5-no-member"
G=$(curl -sS "$API/groups" -H 'Content-Type: application/json' -d '{"name":"QA AC5"}' | jq -r .id)
curl -sS "$API/groups/$G/settlement" -o "$OUT/settlement.json" -w '%{http_code}\n' > "$OUT/status.txt"
```

Verdict:

```bash
{ jq '. == 200' "$OUT/status.txt"
  jq '. == []' "$OUT/settlement.json"
} | tee "$OUT/verdict.txt"
```

PASS: two lines, both `true`. A body of `null` is FAIL.

## 9) AC6: a group id that does not exist

`GET /groups/{groupId}/members` for the same id shows the problem shape the other calls use.

```bash
OUT="$QA_DIR/ac6-unknown-group"
curl -sS "$API/groups/does-not-exist/settlement" -o "$OUT/settlement.json" -w '{"code":%{http_code},"type":"%{content_type}"}\n' > "$OUT/response.json"
curl -sS "$API/groups/does-not-exist/members" -o "$OUT/members.json" -w '{"code":%{http_code},"type":"%{content_type}"}\n' > "$OUT/members-response.json"
```

Verdict:

```bash
{ jq '.code == 404 and (.type | startswith("application/problem+json"))' "$OUT/response.json"
  jq '.status == 404 and .title == "Not Found" and .detail == "group not found"' "$OUT/settlement.json"
  jq -n --slurpfile x "$OUT/settlement.json" --slurpfile y "$OUT/members.json" '$x == $y'
  jq -n --slurpfile x "$OUT/response.json" --slurpfile y "$OUT/members-response.json" '$x == $y'
} | tee "$OUT/verdict.txt"
```

PASS: four lines, all `true`.

## 10) Clean up

Stops the copy and deletes its data, which removes every group made above. The evidence stays.

```bash
ostler env down --copy qa-settlement 2>&1 | tee "$QA_DIR/setup/stack-down.txt"
ostler env ls | tee "$QA_DIR/setup/stack-after.txt"
(cd "$QA_DIR" && find . -type f ! -name manifest.txt | sort) | tee "$QA_DIR/manifest.txt"
grep -r . "$QA_DIR" --include='*verdict.txt'
```

PASS: `stack-after.txt` names no copy `qa-settlement`, `manifest.txt` lists every file below, and the last command prints 18 lines, all `true`.

## Evidence manifest

Paths are under `<story-folder>/qa/`.

Setup
- `setup/build.txt`: the branch and commit under test
- `setup/stack-up.txt`, `setup/smoke.txt`: the stack came up and the API writes to the store
- `setup/stack-down.txt`, `setup/stack-after.txt`: the copy is gone
- `manifest.txt`: the files this run wrote

AC1, signed balances
- `ac1-signed-balances/members.json`, `expense.json`: the members, their order and the bill
- `ac1-signed-balances/status.txt`, `settlement.json`, `verdict.txt`: `200`, with 6000, -3000, -3000
- `ac1-signed-balances/late-joiner-settlement.json`, `late-joiner-verdict.txt`: Dan shares the earlier bill

AC2, zero sum
- `ac2-zero-sum/expense-ana.json`, `expense-ben.json`, `expense-chloe.json`: the three uneven bills
- `ac2-zero-sum/settlement.json`: 391, 168, -559
- `ac2-zero-sum/expense-highest.json`, `settlement-highest.json`: the highest amount still adds up to zero
- `ac2-zero-sum/expense-refused.json`, `settlement-after-refusal.json`: one cent more is refused and changes nothing
- `ac2-zero-sum/verdict.txt`: the five checks

AC3, leftover cents
- `ac3-leftover-cents/100-Ana.json`, `100-Ben.json`, `100-Chloe.json`, `100-expense.json`, `100-settlement.json`: -33, 66, -33
- `ac3-leftover-cents/200-Ana.json`, `200-Ben.json`, `200-Chloe.json`, `200-expense.json`, `200-settlement.json`: -67, 133, -66
- `ac3-leftover-cents/verdict.txt`: the two checks

AC4, no expense
- `ac4-no-expense/status.txt`, `settlement.json`, `verdict.txt`: `200`, with a zero for each member

AC5, no member
- `ac5-no-member/status.txt`, `settlement.json`, `verdict.txt`: `200`, with `[]`

AC6, unknown group
- `ac6-unknown-group/response.json`, `settlement.json`: `404` and the problem body
- `ac6-unknown-group/members-response.json`, `members.json`: the same answer from the member list
- `ac6-unknown-group/verdict.txt`: the four checks
