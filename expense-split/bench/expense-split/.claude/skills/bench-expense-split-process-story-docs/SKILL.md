---
name: bench-expense-split-process-story-docs
description: "Epic and story documentation hierarchy — directory layout, bookkeeping files, artifact naming, and status tracking."
metadata:
  generated_by: farrier
  source: library/skills/process/process-story-docs/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-process-story-docs/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Story & Epic Documentation Management

This skill defines the canonical layout and bookkeeping rules for epic/story documentation hierarchies. Load it whenever reading, writing, or reasoning about `docs/epics/`, `docs/specs/`, or story status tracking.

The `docs/` knowledge hierarchy follows the **ostler / Open Knowledge Format (OKF)** model: every entity is a markdown **Concept** (a `.md` file with YAML frontmatter whose required key is `type`), and its **identity is its file path**. **ostler is the only tool that allocates ids and mutates structure** — you never hand-edit the queue, hand-write seed/dependency records, or mint ids yourself. The authoritative format definition is `ostler/SPEC.md`.

## Slugs

`<epic-slug>` and `<story-slug>` are the folder names used throughout this layout. **The allocated ID IS the slug** for project-prefixed entities.

`ostler` owns id allocation: the `ostler create epic|story|feature` commands allocate the next `<prefix>-<n>` id atomically, scaffold the canonical markdown, and (for stories) add the `### <slug>` block to the epic's `## Stories`. There is no separate id allocator.

```bash
# Create an epic — allocates the id and scaffolds docs/epics/<name>/epic.md:
ostler create epic profile-form-rewrite --title "Profile Form Rewrite" --json   # prints {"ok":true,"id":"pred-7",...}

# Create a story under it — allocates the id, scaffolds story.md, records the edge:
ostler create story profile-form-rewrite 01-restore-email-validation \
  --title "Email Validation Rules" --covers email-validation --depends 00-shell
```

Use the epic `<name>` (a kebab slug) as the epic folder; pass the desired story `<slug>` to `ostler create story`. The same slug is referenced in the epic's `## Stories` section, `docs/specs/`, and `## Implementation Status` links — keep it consistent.

## Directory Hierarchy

```
docs/epics/
├── index.md                                  # ordered epics queue (OKF bundle index; managed via `ostler todo`)
├── <epic-slug>/                              # e.g. PROJ-10 or profile-form-rewrite
│   ├── epic.md                               # SINGLE SOURCE OF TRUTH: narrative + ## Seeds + ## Stories (DAG)
│   ├── epic-journey.md                       # cross-story corridor (optional; see below)
│   └── stories/
│       ├── <story-slug>/                     # e.g. PROJ-42 or 01-restore-email-validation
│       │   ├── story.md
│       │   └── qa/                           # raw QA evidence (screenshots, logs, fixtures)
│       └── ...
└── ...
docs/specs/
└── <story-slug>/                             # planning and verification artifacts
    ├── executive.md
    ├── plan.md                               # single-layer stories
    ├── plan-overview.md                      # multi-layer stories
    ├── plan-<layer>.md                       # one file per layer touched (project-defined)
    ├── plan-review.md
    ├── plan-review.json
    ├── review.md
    ├── review.json
    ├── qa.md
    └── qa.json
```

Story files live at:

`docs/epics/<epic-slug>/stories/<story-slug>/story.md`

All AI-produced planning and verification artifacts for a story live at:

`docs/specs/<story-slug>/`

Use the story folder name as `<story-slug>` unless the caller provides a specific slug. Do not write plans under the story folder; the exception is raw QA evidence, which belongs in the story-local `qa/` directory.

## Artifact Names

| File | Purpose |
|------|---------|
| `executive.md` | Human-readable planning summary |
| `plan.md` | Plan for single-layer stories |
| `plan-overview.md` | High-level plan for multi-layer stories |
| `plan-<layer>.md` | Layer-specific plan (names are project-defined) |
| `plan-review.md` | Plan review findings |
| `plan-review.json` | Machine-readable plan review result |
| `review.md` | Implementation review findings |
| `review.json` | Machine-readable implementation review verdict |
| `qa.md` | Operator-facing QA report |
| `qa.json` | Machine-readable QA result |

## Implementation Status Shape

Every `story.md` must have an `## Implementation Status` section. Add it near the top if absent.

```markdown
## Implementation Status

- **Status**: Not started | Planned | Plan reviewed | Implemented | Reviewed | Review fixes applied | QA fixes applied | QA passed | Blocked
- **Plan**: `docs/specs/<story-slug>/`
- **Review**: `docs/specs/<story-slug>/review.md`
- **QA**: `docs/specs/<story-slug>/qa.md`
- **Verification**:
- **Remaining follow-ups**:
```

Only mark `QA passed` after review fixes are resolved, QA evidence has been written, and QA result is `Pass`. When QA fails, keep the status at the last completed stage or `QA fixes applied` after a fix attempt, and document the failure in `qa.md`.

Story status changes go through `ostler set-status <story-slug> "<status>"`, which writes the status into the story's frontmatter / `- **Status**:` line.

## The epic Concept (`epic.md`) — single source of truth

An epic's `epic.md` is the source of truth for the epic's narrative **and** its seeds **and** its story dependency-DAG. Seeds and stories fold into two canonical sections that ostler parses by exact heading; there are no separate seed or dependency files.

```markdown
---
type: epic
id: pred-15
title: <Title>
status: planned
---
# Epic: <Title>

<narrative: goal, why-this-epic, method/source-of-truth, scope, epic-level acceptance>

## Seeds
### <seed-id>
- status: researched
- surface: <surface>
- legacySurface: <optional>
- backing: <optional>
- prerequisites: <optional>
- sourceBullet: <verbatim backlog bullet this seed came from>
<one prose summary paragraph for the seed>

## Stories
### <story-slug>
- title: <Story title>
- id: <story-id>
- covers: <seed-id>, <seed-id>      (or `(none)` when seedless)
- depends on: <slug>, <slug>         (or `(none)`)
```

- A **seedless epic** simply omits `## Seeds` (or leaves it empty).
- `## Seeds` is managed via `ostler seed add <epic> <seed-id> [--status …] [--summary …] [--surface …] [--legacy-surface …] [--backing …] [--prerequisites …] [--source-bullet …]` (and `ostler seed remove`). The first paragraph after the metadata bullets is the seed `summary`. The `status` is one of `backlog|researched|covered|resolved|dropped|deferred`.
- `## Stories` is managed via `ostler create story <epic> <slug> --title "…" [--covers seed-id1,seed-id2] [--depends slugA,slugB]`. `covers:` → the seed ids the story covers (`(none)` when seedless); `depends on:` → the sibling story slugs it depends on (`(none)` when independent). Optional `- phase: …` / `- effort: …` bullets may be added. The dependency graph must be acyclic and may not reference another epic's seeds or stories.

## Epics Queue: `docs/epics/index.md`

`docs/epics/index.md` is the epics bundle's **OKF index**: an **ordered** list of the epics to be worked, in coding order. Epic-coder reads this ordering to walk the queue.

It is managed via `ostler todo`:

```bash
ostler todo add <epic-slug>            # append the epic to the queue
ostler todo add <epic-slug> --front    # prepend it
ostler todo list [--json]              # read the ordered queue
ostler todo prune <epic-slug>          # remove an epic
ostler todo reorder <slug-a> <slug-b>  # set explicit order
```

Rules:
- Check the queue (`ostler todo list`) before creating new epics to avoid duplicates.
- After creating new epics, `ostler todo add` their slugs.
- Epic-coder prunes completed epics (all stories `QA passed`) automatically.

## New Project Setup

When creating a new project's doc scaffold from scratch:

1. The epics queue (`docs/epics/index.md`) is created/extended via `ostler todo add` as you create epics — there is no separate queue file to hand-author.
2. For each epic, `ostler create epic <slug> --title "…"` (allocates the id and scaffolds `epic.md` with empty `## Seeds` + `## Stories`), then `ostler todo add <slug>`.
3. Add seeds with `ostler seed add <epic> <seed-id> …`.
4. For each story, `ostler create story <epic> <slug> --title "…" [--covers …] [--depends …]` (allocates the id and scaffolds `story.md` under `docs/epics/<epic-slug>/stories/<story-slug>/`).
5. Each `story.md` is scaffolded with `## Context`, `## Acceptance Criteria`, and `## Implementation Status` (`- **Status**: Not started`); the author fills Context + Acceptance Criteria, and status changes go through `ostler set-status`.
6. Create `docs/specs/` — coder workflows populate it as stories execute.

## Epic Journey (`epic-journey.md`)

When an epic contains two or more stories that share a navigation seam — a created object is
opened in a later story, a flash from one story is visible on the next page, a return flow
crosses story boundaries — add an `epic-journey.md` to the epic folder. This is optional for
single-surface epics; recommended for multi-surface ones.

`epic-journey.md` documents one end-to-end corridor that crosses story boundaries. It is owned
by the epic, not any single story. Run it manually at **epic close** (after all stories pass
their individual QA) against the real stack before merging the epic PR.

Format:

```markdown
# Epic Journey: <epic-slug>

## Corridor

1. Start: sign in as <role> via the sign-in page (never deep-link)
2. Navigate to <surface A> via <UI path>
3. Perform <action> → assert <flash key / visible text> fires and clears
4. Navigate to <surface B> via <UI path> → assert <value from step 3> persists
5. Navigate back → assert <return state matches legacy>
…

## Pass rule

Every step completes without a 5xx or error overlay, and each cross-story assertion holds.
```

The coder workflow does not run this automatically; the operator (or the last story's QA agent)
executes the corridor manually after the final story passes. A failure at epic close is a
blocking defect — do not merge the epic PR until it passes.

## Epic-Coder Integration

Epic-coder executes the queue by:

1. Reading the epics queue (`ostler todo list` / `docs/epics/index.md`) → ordered list of epic slugs.
2. For each epic, reading the `## Stories` section of `epic.md` → the stories and their edges.
3. Topologically sorting stories by their `depends on` edges; skipping stories where status is `QA passed`.
4. Running plan → implement → review → QA on the first incomplete story.
5. Committing the story, looping to step 3.
6. When an epic's last story passes QA, opening a PR, gating CI, and merging before cutting the next epic branch.

If `make agent-native` doesn't pick up your epics, debug in order:

1. Confirm the epics queue is populated: `ostler todo list`.
2. Confirm each epic's `## Stories` section lists stories with `id`, `covers`, and `depends on` bullets (and run `ostler doctor --epic <epic>` for graph integrity).
3. Run the story selector manually: `python3 .agents/workflows/coder/scripts/select-next-story.py`
4. Confirm every `story.md` has a `- **Status**: …` line.
5. Watch the coder log: `tail -f .agents/runs/coder.log`

## Stop Conditions

Stop and report a blocker when:

- the story requires a product decision not already documented
- the implementation would exceed story scope
- plan review finds required changes before implementation can begin
- the epic's `## Stories` dependency graph is inconsistent with the story dependency text and the operator must fix it (`ostler doctor --epic <epic>` reports the breakage)
- review finds critical issues that require replanning
- QA cannot be performed and no acceptable substitute exists
- QA fails and required fixes cannot be completed within story scope
