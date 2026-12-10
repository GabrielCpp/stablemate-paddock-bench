## Independent Story Audit

**Grounding check.** `docs/features` contains only `journeys/index.md` (the journey-writing
convention doc) — no OKF nodes exist for groups, members, or expenses anywhere in the book. The
story's claim that "no OKF node to cite because nothing has been built" is verified true, not just
asserted: `api/internal/core/domain`, `services`, `io/db`, `app/controllers` are empty stubs and
`openapi.yaml` has no expense paths (confirmed against the epic's Seeds section, which states the
same). Compared against the sibling `create-group` and `group-membership` stories in
`0001-groups-and-members`, this story uses the identical greenfield-grounding pattern already
accepted for that epic — backend-only surface, no screen/legacy route/OKF node to cite. This is
the documented "surface does not exist yet" case, not invented scope.

**Journey-complete.** This is a backend-only API surface (confirmed: epic's Method section judges
fidelity against "the running API" via HTTP, not a UI). `docs/features/journeys/` has no flow
files (only the index/convention doc), so there is no documented user journey this story's surface
participates in. No journey, chrome-presence, or transient-feedback AC is owed here — inapplicable
by project shape, not a gap.

**Observable + verifiable, per AC:**
- AC1 (success, response reflects payer/amount/description) — verifiable via HTTP response body.
  Sound.
- AC2 (nonexistent group → 4xx) — verifiable via status code. Sound.
- AC3 (non-member payer → 4xx) — verifiable via status code. Sound.
- AC4 (missing/invalid amount → 4xx, with concrete examples: zero, negative, non-numeric) — the
  parenthetical examples remove the "reasonable defaults" ambiguity a bare "invalid amount" would
  have left. Sound.
- AC5 (missing description → 4xx) — verifiable. Sound.
- AC6 (end-to-end: create group with members, record expense, get confirmation) — matches the
  epic's Method requirement to exercise the running server, not just unit-test the layers. Sound.

**No hidden decisions.** Checked each AC for legacy-behavior hand-waving, "reasonable defaults," or
unresolved product/UX calls: none found. AC4's examples pin down what "invalid" means instead of
leaving it to the coder to guess. The one true open point — internal representation of `amount`
(e.g. integer cents vs. decimal) — is an implementation detail with no externally observable
behavior difference the AC needs to pin down, so it is not a hidden product decision.

**Verdict: upheld.** No AC is vague, ungrounded, or missing a journey/chrome obligation the surface
actually owes.

```json
{
  "status": "passed",
  "notes": "Independently re-verified: docs/features has no expense/group OKF nodes (confirmed empty domain/service/db/controller stubs and no openapi expense paths), matching the story's greenfield claim and the accepted pattern from sibling stories create-group/group-membership; no journey files exist so no journey-completeness obligation applies to this backend-only API surface; all 6 ACs are observable via HTTP status/response body and free of hidden decisions (AC4 pins down 'invalid amount' with concrete examples)."
}
```
