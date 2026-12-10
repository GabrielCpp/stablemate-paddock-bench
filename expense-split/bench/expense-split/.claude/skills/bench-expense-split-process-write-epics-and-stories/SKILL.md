---
name: bench-expense-split-process-write-epics-and-stories
description: "Decompose a feature/topic into epics and stories with adaptive clarifying questions and dependency analysis."
metadata:
  generated_by: farrier
  source: library/skills/process/process-write-epics-and-stories/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-process-write-epics-and-stories/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Write Epics and Stories from a Topic

Use this skill to turn a feature idea, product requirement, or technical initiative into a coherent set of epics and stories. The agent asks adaptive clarifying questions based on the problem domain before decomposing the work.

## Workflow

### Step 1: Research the Codebase & Check Epic Bookkeeping

Before asking ANY questions, research what's already known:

- Read the root **CLAUDE.md** or **README.md** for project context, tech stack, patterns
- Check **existing epics** and **stories** for style, structure, naming conventions
- Check the **epics queue** (`ostler todo list`, backed by `docs/epics/index.md`) to see what epics are already drafted or in progress
- Scan the **directory structure** to understand the project layout
- Review existing **skills** and **generated instructions** to understand project constraints
- Check **agents.yml** for template values, project name, services involved
- Look for relevant **code patterns** or **architecture diagrams**

This research tells you:
- ✓ The tech stack (Go API, Flutter app, Pulumi, etc.)
- ✓ The project values and constraints (design philosophy, security stance, data store)
- ✓ Existing patterns (how stories are written, naming conventions, artifact locations)
- ✓ Team structure and ownership boundaries
- ✓ What skills already exist and what they cover
- ✓ What epics have already been written or are pending (from the epics queue, `ostler todo list`)

### Step 2: Clarifying Questions (Adaptive, Only for Unknowns)

After research, ask clarifying questions **only for things that are unclear from the codebase/skills**.

**DO NOT ask** about things already clear from research:
- Project tech stack (read from README, CLAUDE.md, agents.yml)
- Artifact paths and naming conventions (read from existing epics/stories)
- Reusable skills and patterns (read from skill descriptions)
- Project design philosophy (read from README, root skill)
- Data stores, platforms, services (read from project config)

**DO ask** about:
- **Unclear scope** — if the description is ambiguous, ask what the user means
- **Business outcomes** — what should the user be able to do when this is done? (if not obvious from description)
- **Design or UX specifics** — if there's a Figma or existing UI to match, ask for a link
- **Behavioral preservation** — if this is a rewrite, ask what MUST stay identical (if not clear from existing code)
- **Phasing and milestones** — if the work is large, ask if it should sequence (MVP first, then enhancements)
- **Unknown dependencies** — if it's unclear whether this blocks or is blocked by other work, ask
- **Custom constraints** — if the project has unique requirements not captured in the skills/README, ask

**Example: Don't ask this**
- "What platforms does this touch?" (check README, CLAUDE.md, agents.yml first — they already say!)
- "Does this follow existing patterns?" (check the codebase — if patterns exist, they're already used)
- "What are the artifact paths?" (read existing stories — they show the standard path)

**Example: Do ask this**
- "You said 'rewrite the auth flow' — does the new version have to support the old password format for migration, or is this a hard cutoff?" (behavior preservation)
- "This touches the API, Flutter app, and Pulumi — should the API story ship first, or can they go in parallel?" (sequencing)
- "I see Figma designs for the new profile form — should this be pixel-perfect or is it okay to improve the layout?" (visual fidelity)

### Step 3: Decompose Into Epics & Stories

Using the research + user answers, decompose into epics:

1. **Identify epics** — what are the cohesive goals? Reference existing epics in the project for structure/style
2. **List story candidates** — what is the breakdown within each epic? Reference existing stories for scope/naming
3. **Surface dependencies** — which stories sequence? Which epics sequence? Use the tech stack (known from research) to identify ordering
4. **Identify ACs that matter** — what acceptance criteria capture the constraints they described?
   - Example: if rewrite and they said "form validation must match old version", add AC: "Form validation rules match old code"
   - Example: if they reference an existing UI, add AC: "Layout matches [Figma link]"
   - Use project-specific AC patterns from existing stories

**Reference the existing epics and stories in the codebase** — they are your template for structure, naming, and detail level.

### Step 4: Generate Artifacts

Output (using the project's existing style as a template):

1. **Epic outline** — for each epic: name, goal, scope, key stories, dependencies (see existing epics for structure)
2. **Story sketches** — for each story: title, summary, acceptance criteria (reference existing stories for detail level)
3. **Dependency map** — which epics sequence? Which stories sequence? Why?
4. **Next step** — point to the project's story template and artifact paths (from CLAUDE.md or existing stories)

---

## Example: Research-First Approach

**User says:** "Rewrite the profile creation form from the old app."

**You research:**
1. Read README → understand what the project is, what platforms it targets, tech stack overview
2. Check existing stories in `docs/epics/` → see naming conventions (kebab-case), AC style, artifact paths, scope level
3. Load project-specific write-epics-and-stories skill → understand this project's patterns and constraints
4. Check `agents.yml` and CLAUDE.md → confirm project structure, services involved, data model
5. Look at existing form stories → understand what "form rewrite" means in this codebase (preservation of validation, UI parity, etc.)

**You infer from research:**
- ✓ Know the tech stack and services involved — understand what stories to create
- ✓ Know how rewrites are done in this project — understand what to ask about (visual parity, behavior preservation, etc.)
- ✓ Know the state management / data access patterns — understand the implementation approach
- ✓ Know existing skills — understand what patterns and examples to reference

**You ask ONLY for unknowns:**
- "I see the old form at [old code path]. Does the new version need pixel-perfect layout matching, or is it okay to improve the design per [Figma link if available]?"
- "Should this integrate with the existing Firestore profile model, or is this form separate?"
- "Are there image uploads in this form? (I see other forms use acme-flutter image patterns)"

**You decompose** (using the acme story template):
- Epic: "Profile Form Rewrite" (from existing epic naming style)
- Stories:
  1. Define form OpenAPI contract (if API-backed)
  2. Implement form UI with Flutter (faithful to layout + approved improvements)
  3. Add form validation (email, phone, name, etc.)
  4. ACs reference: existing validation rules, Figma link for design parity, screenshot comparison

---

## Example: New Feature with Research

**User says:** "Add suggestions to the feed."

**You research:**
1. Read existing stories in `docs/epics/` → understand how similar features work, API patterns, AC detail level
2. Load the project-specific write-epics-and-stories skill → understand data model, patterns, dependencies
3. Check design docs → see what the UI should look like
4. Scan existing code for similar features → understand what data is available, what integrations exist

**You infer from research:**
- ✓ Know the data model and how to access it
- ✓ Understand what integration points exist
- ✓ Know where this feature fits in the existing architecture

**You ask ONLY for unknowns:**
- "How many suggestions should show at once? (existing similar features show X, is that the target?)"
- "Should users be able to dismiss or hide suggestions? (I don't see this in existing features)"
- "Should suggestions have explanations or context? (what would be helpful?)"

---

## Example: Migration with Research

**User says:** "Migrate auth from custom to a new system."

**You research:**
1. Read the project-specific write-epics-and-stories skill → understand migration patterns
2. Check existing auth epic in `docs/epics/` → see how prior migrations were done, use as template
3. Check CLAUDE.md → understand the legacy system being replaced
4. Scan the data model → understand user tables, roles, how they're stored
5. Look at code paths → understand where auth validation happens

**You infer from research:**
- ✓ This is a legacy-to-modern migration → know the context from CLAUDE.md
- ✓ Migration patterns documented → know the approach (lazy migration, verification, credential linking)
- ✓ Roles/permissions exist → know they must be mapped
- ✓ database is involved → know the data access layer

**You ask ONLY for unknowns:**
- "Is the migration in progress or starting fresh? (I see patterns but want to know current state)"
- "Are there external systems still using the old auth?" (not mentioned in docs)
- "Should we support gradual rollout (old and new side-by-side) or hard cutoff?" (not specified)

---

## Key Principles

1. **Research first, ask second** — read the codebase before asking questions. Only ask about things unclear from docs/code/skills.
2. **Use existing stories as templates** — they show structure, AC detail level, naming, and what "done" looks like in this project.
3. **Preserve constraints in ACs** — if they said "form validation must match", that's an AC. Reference the source (old code, Figma, existing behavior).
4. **Dependencies from tech stack** — the agents.yml and tech stack tell you what services/layers are involved; use that to identify epic/story sequencing.
5. **Reference existing skills** — if stories should follow a pattern (Riverpod state, sqlc queries, Pulumi resource patterns), they're already in the project skills.

---

## Output Format

For each epic and story, be clear about:

- **What must stay identical** (for rewrites) — so ACs can verify it
- **What can change** (for redesigns) — so builders know what's flexible
- **Technical decisions** — what contracts, APIs, data models are needed first?
- **Ownership** — who implements each epic/story? (web team, backend team, infra, etc.)
- **Sequencing** — what blocks what?
- **Success criteria** — how do we verify? (side-by-side comparison, metrics, user testing, etc.)

---

## Epic Bookkeeping & New Project Setup

After generating epics and stories, scaffold the hierarchy with `ostler` (which allocates ids and writes the structure) per [`../bench-expense-split-process-story-docs/SKILL.md`](../bench-expense-split-process-story-docs/SKILL.md). That skill is the single source of truth for directory layout, the `epic.md` body grammar (its `## Seeds` and `## Stories` sections), the `docs/epics/index.md` queue managed via `ostler todo`, the `## Implementation Status` shape, and epic-coder integration rules.

---

## Key Principles

1. **Research first, ask second** — read the codebase before asking questions. Only ask about things unclear from docs/code/skills.
2. **Use existing stories as templates** — they show structure, AC detail level, and naming conventions for this project.
3. **Preserve constraints in ACs** — if they said "form validation must match", that's an AC. Reference the source (old code, Figma, existing behavior).
4. **Dependencies from tech stack** — the agents.yml and tech stack tell you what services/layers are involved; use that to identify epic/story sequencing.
5. **Reference existing skills** — if stories should follow a pattern (Riverpod state, sqlc queries, Pulumi resource patterns), they're already in the project skills.
6. **Epic-coder structure matters** — if the project uses coder, follow the exact structure for the epic's `## Stories` dependency edges and story.md status lines (all written via `ostler`) so it can auto-execute.
