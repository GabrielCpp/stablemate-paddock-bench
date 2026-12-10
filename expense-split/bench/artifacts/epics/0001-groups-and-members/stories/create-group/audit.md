# Audit: create-group

## Independent Story Audit

Story cites no OKF nodes — verified this is legitimate: `docs/features/` contains only the generic
`journeys/index.md` template, no per-flow or per-surface nodes exist anywhere in the book, and this
is a backend-only, greenfield seed (`group-create` in `epic.md`: `surface: missing`, `legacySurface:
none`, `openapi.yaml` has no paths). There is no UI, so no journey applies. Grounding for this story
is therefore judged against the epic's `## Epic-level acceptance` and `## Seeds > group-create`
sections, which is the only evidence available for an unbuilt backend surface.

1. **Observable + verifiable** — checked each AC against "could a person calling the running API see
   this." All six ACs describe request/response behavior (identifier returned, name round-trips
   exactly, fetch-after-create returns the same group, empty/whitespace name → client error not a
   500/panic, unknown id → not-found not a 500/panic, duplicate names get distinct ids). None rely on
   an implementation detail (no DOM selector, no internal field name, no "performant"/"looks right"
   language). No weakness found.

2. **Grounded** — cross-checked against epic.md:
   - AC1 (create + stable id) ↔ epic-level acceptance bullet "A group can be created via the API
     with a name and gets a stable identifier." Direct match.
   - AC2 (exact name, no trimming beyond whitespace) ↔ epic goal "give it a name" + seed
     `group-create` behavior "give it a name." The no-silent-modification constraint is a
     reasonable tightening of "give it a name," not invented scope.
   - AC3 (fetch by id returns same group) ↔ story's own Context ("that identifier can be used to
     look the group up again") plus the structural need for `group-membership` (which the epic
     says `depends on: create-group` and needs to resolve a group by id before adding/listing
     members). Not a separate invented feature — it's the minimum surface the dependent story
     requires and the epic's Method section frames fidelity as "live HTTP behavior," which requires
     a read path to verify AC1 and AC3 at all.
   - AC4 / AC5 (clean 4xx on bad input / missing id) ↔ epic-level acceptance bullet "Attempting to
     add members to, or list members of, a group that doesn't exist fails clearly (not a
     500/panic)" — same clean-failure standard, applied one layer earlier (group creation/lookup
     itself). Consistent extension, not new scope.
   - AC6 (duplicate names, distinct ids) ↔ epic goal implies groups are independent resources;
     nothing about names is described as unique, so this AC affirmatively rules out an unstated
     uniqueness constraint rather than inventing one. No weakness found.

3. **No hidden decisions** — scanned for vague/open-ended phrases ("reasonable defaults", "match
   legacy behaviour", "the usual states", unspecified error format). Found none: AC4/AC5 explicitly
   bound the vague area by naming what must NOT happen (500, panic) and requiring "clear client
   error" / "clear not-found response" — the coder chooses the exact status code/body shape, which
   is ordinary REST implementation latitude, not a product/UX decision left open. No weakness found.

4. **Journey-complete for the surface** — this is a backend-only API surface with no UI and no user
   journey; `docs/features/journeys/` has no flow node for anything in this repo. The exception in
   the audit instructions (surface doesn't exist yet → no book node, judge against cited
   design/spec instead) applies, and the story explicitly states this in its Context. There is no
   chrome/transient-feedback requirement to miss because there is no UI. No weakness found.

**Verdict: upheld.** Could not refute any AC on any axis — each traces to the epic's stated scope
or acceptance criteria, each is observable/verifiable via the running API, and no hidden
product decision is left for the coder to make.

```json
{
  "status": "passed",
  "notes": "Independently re-checked all 6 ACs for observability, grounding against epic.md's epic-level acceptance and group-create seed (no OKF nodes exist since this is a greenfield backend-only surface, confirmed docs/features/ has no relevant nodes), hidden-decision phrasing, and journey-completeness (n/a, no UI/journey for this surface); found no weakness on any axis."
}
```
