## Independent Story Audit

**Surface status**: confirmed greenfield — `api/internal/core/domain`, `services`, `io/db`,
`app/controllers` are empty `doc.go` stubs and `api/pkg/api/openapi.yaml` has `paths: {}`. No OKF
node exists for this surface, consistent with the epic seed's `surface: missing`. No journeys
apply — this is a backend-only REST endpoint with no UI, so criterion 4 (journey-completeness) is
not applicable in the UI-flow sense; instead I checked whether the epic-level acceptance criteria
are all covered by an AC (they are: per-member balance, sums to zero, zero-expense group, bad
group id all present).

### AC-by-AC

1. **"returns a balance ... for every member"** — observable via the endpoint response, grounded
   in epic acceptance ("returns a per-member balance ... for every member"). Upheld.
2. **"signed balances ... sum to zero"** — observable/verifiable via response, grounded in epic
   acceptance. Upheld.
3. **"group with members but no recorded expenses returns a zero balance ... not an error"** —
   observable, grounded in epic acceptance. Upheld.
4. **"nonexistent group id returns a clear error ... not a crash or 500"** — observable, grounded
   in epic acceptance, mirrors the established pattern from `expense-record`/`expense-list`
   stories (4xx not 500). Upheld.
5. **"end-to-end ... produces balances that match hand-computed expectations"** — **refuted**.
   I checked whether the split algorithm needed to "hand-compute" an expected balance is stated
   anywhere the coder or QA can reach. It is not in the story. The epic's `## Method` section
   states the intended rule off to the side ("splitting each expense's cost across the group's
   members and netting per-person totals" — i.e., every expense is split evenly across *all*
   current group members), but the story's Context and ACs never restate this. I also checked
   `expense-record`'s story/epic (the only other seed this story depends on): its domain model is
   payer + amount + description only — there is **no per-expense participant/beneficiary list**
   anywhere in the codebase or docs. That means "split across the group's members" is not an
   inference a coder can safely make from data alone; it is a product decision (equal split
   across the *whole* group vs. only expense participants — the latter isn't even representable
   given expense-record's schema, but a coder without the epic's Method section in hand could
   still ship the wrong denominator, e.g. splitting only among members present at group-creation
   time vs. all current members, or mishandling a payer who is also a beneficiary). Because AC 5's
   pass/fail condition ("match hand-computed expectations") is undefined without this rule being
   stated in the story itself, QA cannot verify it and a coder could reasonably build a different
   split semantics than intended.

### Verdict

Refuted on AC 5: the settlement/split algorithm (equal split of each expense across all current
group members, netted against what each member paid) is asserted only in the epic's Method
section, not in the story's Context or Acceptance Criteria. The story needs an explicit AC (or a
Context sentence) stating the split rule in concrete terms, since it's the one piece of business
logic this whole story exists to implement and no other cited source pins it down for the coder.

```json
{
  "status": "failed",
  "notes": "AC 5 ('end-to-end ... produces balances that match hand-computed expectations') is unverifiable as written: the story never states the settlement/split algorithm (how each expense's cost is divided across members before netting). The only place this is stated is the epic's Method section ('splitting each expense's cost across the group's members and netting per-person totals'), which the story doesn't cite or restate. expense-record's domain model (payer + amount + description, no participant/beneficiary list) confirms there's no per-expense split data to derive this from, so 'split across the group's members' is a product decision, not an inference. Fix: add an explicit AC or Context sentence stating the rule in concrete terms, e.g. 'each expense's amount is split evenly across all current members of the group; a member's balance is the sum of what they paid minus the sum of their even shares of every expense,' so a coder can implement it and QA can hand-compute an expected result to check AC 5 against."
}
```

---

## Independent Story Audit (re-audit — current story revision)

The story has since been revised: `## Context` now contains an explicit **Decision** paragraph
("each expense's amount is split evenly across all current members of the group; a member's
balance is the sum of what they paid across all recorded expenses minus the sum of their even
share (amount / member count) of every expense"). This resolves the prior audit's AC 5 finding —
the split rule is now stated in the story itself, not only in the epic's Method section. I
re-judged the story fresh against this revision rather than assuming the prior finding still
applies.

**Re-confirmed surface state**: `api/internal/core/{domain,services,io/db}` and
`app/controllers` are still empty `doc.go` stubs, `openapi.yaml` is still `paths: {}`, and
`docs/features` still contains only the generic `journeys/index.md` template — no feature nodes
exist for groups, expenses, or settlement. This matches the epic seed's `surface: missing` and
means there is genuinely nothing else to cite; the story's own stated Decision is the grounding
evidence here, same role a cited OKF node would play for an existing surface.

### AC 1 — settlement returns a balance for every member
Observable by calling the running endpoint; verifiable by inspecting the response. Matches the
epic-level AC verbatim. **Not refuted.**

### AC 2 — signed balances sum to zero
Observable/verifiable by summing the response. Grounded in the epic goal/sourceBullet. **Checked
for a hidden decision**: the stated rule is `amount / member count` per expense. For amounts that
don't divide evenly by the member count (e.g. $10.00 across 3 members), naive division produces
a per-member share that, summed back up and subtracted from the total, will not net to exactly
zero unless there's a remainder-allocation rule (which member absorbs the leftover smallest
currency unit) and a fixed-point (not floating-point) computation. The story states the *split
formula* but not how remainders are reconciled so the "sum to zero" invariant holds exactly. This
is a genuine build-time decision, not an internal implementation detail a coder could safely
default however they like — different reasonable choices (round each share, then adjust the
payer's own share by the residual; vs. distribute leftover cents across members in id order)
produce different per-member numbers, which directly changes what AC 5's "hand-computed
expectations" must equal. **Refuted — hidden decision affects both AC 2 and AC 5.**

### AC 3 — members but no expenses → zero for everyone, not an error
Unambiguous, observable, grounded in epic-level AC. **Not refuted.**

### AC 4 — nonexistent group id → clear error, not a crash/500
Observable/verifiable. Slightly looser than sibling stories (`create-group`, `group-membership`,
`expense-record`, `expense-list`), which all say "clear client error (4xx)" — this AC omits the
"(4xx)" qualifier. Checked the repo for a shared error-handling convention: a dedicated skill
(`.claude/skills/bench-expense-split-go-errors`) codifies how errors are surfaced, so a coder
isn't left inventing this from scratch even though the AC's wording is a notch vaguer than its
siblings. **Not refuted** — wording nit, not an open decision.

### AC 5 — end-to-end create→members→expenses→settle matches hand-computed expectations
The split *formula* is now grounded by the Decision paragraph, so the prior audit's finding (no
stated algorithm) no longer holds. However, "hand-computed expectations... per the even-split
rule" is only unambiguous for inputs where every expense amount happens to divide evenly by the
member count at settlement time. For any other input (the realistic general case — e.g. odd
totals, changing member counts across expenses), two people "hand-computing" the expected result
from the stated rule alone can land on different numbers because the remainder/rounding rule is
unstated. **Refuted for the same underlying gap as AC 2.**

### Journey completeness
N/A — this is a new backend REST endpoint, not a UI surface; the book has no flow nodes for it
(consistent with `surface: missing`), so there is no journey/chrome/transient-feedback criterion
to check coverage against.

## Verdict

The story is much improved over the prior revision (the split algorithm is now explicit), but it
still leaves one concrete build-time decision open: how to reconcile rounding/remainders so
"amount / member count" shares always net to exactly zero across the group, for expense amounts
that don't divide evenly by the member count. That gap is load-bearing for two ACs (2 and 5), not
cosmetic, so the story is not yet coder-ready.

```json
{
  "status": "failed",
  "notes": "AC 2 ('signed balances returned for a group sum to zero') and AC 5 (end-to-end hand-computed match) both depend on the Context's even-split rule ('amount / member count') but the story does not say how to handle amounts that don't divide evenly by the member count (e.g. $10.00 / 3 members = repeating decimal / fractional cents). Without a stated remainder-allocation rule (e.g. represent amounts/shares in integer cents, and assign the leftover cent(s) to a specific member such as the payer, or in a defined order), two implementations of the stated formula can produce different per-member balances and/or fail to sum to exactly zero — which breaks AC 2 as a hard invariant and makes AC 5's 'hand-computed expectations' ambiguous for any non-evenly-divisible test data. Needs: one added sentence to the Decision in Context specifying the remainder/rounding rule (unit of computation + who absorbs leftover), so AC 2 is guaranteed to hold exactly and AC 5's hand-computed expectations are unambiguous for arbitrary test amounts."
}
```

---

## Independent Story Audit (re-audit — remainder rule now specified)

The story has been revised again. `## Context`'s Decision paragraph now reads in full: "All
computation is done in integer cents: each expense's amount in cents is divided by the member
count using integer division, and any leftover cents (amount in cents modulo member count) are
each assigned one cent apiece, in the group's member order, starting from the payer." This is
exactly the gap the prior audit refuted on (AC 2 / AC 5): unit of computation (integer cents, not
floating point), the base-share operation (integer division), and the remainder-allocation rule
(modulo leftover, one cent each, in a fully deterministic order — member order starting from the
payer) are all now pinned down. I re-derived the invariant by hand rather than trusting that the
wording merely *looks* complete: for N members and an expense of A cents, base = A div N, leftover
= A mod N (0 ≤ leftover < N), so leftover members each get one extra cent and the rest get base —
summing the N shares back up gives N*base + leftover = A exactly, so the payer's credit (A) minus
the sum of all shares (A) nets to zero per expense, and therefore across all expenses. The
remainder-order rule ("member order starting from the payer") is also unambiguous: it requires a
defined member order to exist, which `groups-and-members` establishes (membership is a roster,
not an unordered set) — not an invented dependency.

### Re-confirmed surface state
Unchanged from the prior audit: `api/internal/core/{domain,services,io/db}` and `app/controllers`
are still empty `doc.go` stubs, `openapi.yaml` is still `paths: {}`, `docs/features` still has no
feature nodes. Consistent with `surface: missing`; the story's Decision paragraph remains the sole
and sufficient grounding evidence for this new surface.

### AC 1 — balance for every member
Observable/verifiable via the running endpoint; grounded in epic-level AC. **Not refuted.**

### AC 2 — signed balances sum to zero
Re-checked against the now-complete Decision paragraph (integer cents + integer division +
deterministic leftover-cent assignment). Verified by hand-derivation above that the stated
algorithm necessarily produces an exact-zero sum, for any input, not just evenly-divisible ones.
The previously refuted gap (unstated remainder rule) is closed. **Not refuted.**

### AC 3 — members but no expenses → zero for everyone, not an error
Unambiguous, observable, grounded in epic-level AC. **Not refuted.**

### AC 4 — nonexistent group id → clear error, not a crash/500
Same finding as before: wording is a notch looser than sibling stories' "(4xx)" qualifier, but a
project-wide error-handling convention exists (`bench-expense-split-go-errors` skill) so this
isn't an open product/UX decision left to the coder — it's a documented pattern to follow. Testable
via the concrete negative clause ("not a crash or a 500") regardless. **Not refuted** — wording
nit, not a blocking gap.

### AC 5 — end-to-end create→members→expenses→settle matches hand-computed expectations
With both the split formula and the remainder-allocation rule now stated, two people
hand-computing from the Decision paragraph alone will reach the identical per-member result for
*any* input, including non-evenly-divisible amounts and mid-sequence membership changes (the rule
is explicit that it's "all current members of the group" "at settlement time," which resolves the
join-after-expense ambiguity raised in the first audit pass as well). QA can pick arbitrary test
data, apply the stated algorithm by hand, and check the endpoint's output against it. **Not
refuted.**

### Journey completeness
N/A — backend REST endpoint, no UI surface, no flow nodes exist or are expected for this seed
(`surface: missing`). Nothing to check coverage against.

## Verdict

Both AC 2 and AC 5, the ACs refuted in the prior audit pass for lacking a remainder-allocation
rule, are now fully grounded: the Decision paragraph specifies computation unit, base-share
operation, and a deterministic tie-break for leftover cents, closing the gap by hand-derivation
above. No other axis produced a break. The story is coder-ready.

```json
{
  "status": "passed",
  "notes": "Independently re-verified after the story was revised to add the leftover-cent remainder rule: hand-derived that the stated algorithm (integer cents, integer division for the base share, modulo leftover cents assigned one apiece in member order starting from the payer) necessarily sums to exactly zero for any input, closing the AC 2 / AC 5 gap the prior audit pass refuted. All 5 ACs are observable via the running API, verifiable by a QA hand-computing expected balances from the now-complete Decision paragraph, and grounded either in that Decision or the epic's own acceptance criteria; confirmed the surface is still genuinely greenfield (empty domain/service/openapi stubs, no OKF nodes) so the Decision paragraph is the correct and sufficient grounding source. No open product/UX decision remains and there is no UI journey to be incomplete against."
}
```
