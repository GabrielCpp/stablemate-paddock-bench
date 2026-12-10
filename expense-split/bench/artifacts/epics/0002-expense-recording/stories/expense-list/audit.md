## Independent Story Audit

**Scope checked**: `docs/epics/0002-expense-recording/stories/expense-list/story.md` against
`docs/epics/0002-expense-recording/epic.md` (Seeds/Stories) and `docs/features/journeys/` (OKF
book root).

### Grounding

The story cites no OKF node, and correctly so: `docs/features/` contains only
`journeys/index.md` (the journey-format spec itself, no actual flow files) — there is no expense
surface, UI, or journey documented anywhere in the book. This is a backend-only, greenfield API
story, consistent with the epic's Method ("Fidelity is judged against the running API... not the
OpenAPI spec alone") and the `expense-list` seed's own `surface: missing` / `legacySurface: none`
markers. No UI journey axis applies here — there is no UI surface for this epic at all, so
criterion 4 (journey-completeness) has no documented journeys to be missing.

Checked each AC against the epic's Seeds table and epic-level acceptance for invented scope:
- "returns every expense... payer and amount" — matches sourceBullet verbatim ("who paid and how
  much"; no description field claimed, matching the seed's narrower scope for list vs. record).
- "newest first" — matches seed's "ordered newest-first by creation time" and epic-level
  acceptance.
- "no stale/caching gap" — matches epic-level acceptance verbatim ("appears immediately (no
  stale/caching gap)").
- "empty list, not an error" and "unknown group id → 4xx" — matches seed's "empty/unknown group
  handled clearly" and "must 404 cleanly for unknown group id."
- E2E AC — matches epic Method's prescribed verification path (create group with members via
  prior epic, record via expense-record, list and confirm).

No AC asserts behavior beyond what the epic/seed table establishes. No invented scope found.

### Observable + verifiable

All six ACs describe HTTP-observable behavior (response contents, response order, status codes)
that a coder can build against an OpenAPI-defined endpoint and QA can verify by calling the live
API — none rely on internal state, DOM, or vague qualifiers ("works correctly," "reasonable").
Attempted to refute AC3 ("no stale/caching gap") as vague: rejected — it has a concrete,
testable meaning (record then immediately list, expect presence), and it's lifted directly from
the epic's own acceptance language, not invented by the story.

### Hidden decisions

Checked for undecided product/UX questions: none found. Response shape is scoped tightly (payer +
amount only, matching the seed), ordering rule is unambiguous (newest-first by creation time per
the seed), and error handling is binary (4xx vs 500/panic) — no "reasonable defaults" or "usual
states" language present.

### Verdict

Could not refute coder-readiness on any axis. The story is tightly scoped to the epic's seed
table, cites the absence of an OKF surface accurately (there genuinely is none), and every AC is
independently observable and testable against the running API.

```json
{
  "status": "passed",
  "notes": "Independently re-verified: all 6 ACs trace to the epic's expense-list seed/epic-level-acceptance with no invented scope (confirmed docs/features/ has no expense surface or journeys to cite, consistent with the seed's surface:missing marker); all ACs are HTTP-observable/testable; no hidden product/UX decisions found; no UI journey axis applies (backend-only story, no journey files exist in the book)."
}
```
