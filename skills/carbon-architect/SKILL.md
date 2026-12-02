---
name: carbon-architect
description: Mandatory Antigravity two-way swarm delegation between Gemini 4 Carbon (High) and Gemini 4 Neon (Medium). Read and invoke whenever (1) the main chat runs on Neon or Hydrogen and enters architecture/planning or final anti-imitation acceptance (spawn gemini-4-carbon-high), OR (2) the main chat runs on Carbon and needs any code edit >15 lines or >1 file (spawn neon-implementer on gemini-4-neon-medium for bounded Sky Task Contracts).
---

# Two-Way Swarm Model Ladder (`carbon-architect` / `carbon-reviewer` / `neon-implementer`)

This skill explicitly instructs the agent to invoke Antigravity's native `swarm` tool to enforce the 3-tier model ladder deterministically — without manual UI model switching and without `define_subagent` (which drains 4x Gemini quota).

> **Why this skill exists:** In standard `invoke_subagent`, the `Model="pro"` tier alias does not guarantee `Carbon` today and is strictly forbidden as an economy tier (routine scouting/helpers MUST always use `Model="flash"` `Hydrogen` in all modes so future remapping of `"pro"` to Carbon never causes a quota spike). Native `swarm` accepts exact model IDs (`gemini-4-carbon-high`, `gemini-4-neon-medium`, `gemini-4-hydrogen-high`).

---

## Mandatory Two-Way Invocation Rules

- **Scouting (ALL modes):** Always delegate codebase/docs scouting to `invoke_subagent(..., Model="flash")` (`Gemini 4 Hydrogen`).
- **Direction A — Main chat is on `Gemini 4 Neon` (default `Gemini 4 Neon (Medium)`) or `Hydrogen`:**
  1. **Pre-code Architecture & Plan Gate (`carbon-architect`, MANDATORY):**
     - Before coding any non-trivial feature, refactor, migration, parser, or complex bugfix.
     - Worker job: inspect relevant code slices (strictly read-only), decompose the work into Sky Task Contracts (`Goal`, `Known Facts`, `Allowed Reads`, `Write Scope`, `Numbered Checks` `C1..Cn`), and hunt for race conditions, missed callers, and edge cases.
  2. **Post-gate Acceptance & Anti-Imitation Review (`carbon-reviewer`, MANDATORY):**
     - Run **strictly after** the orchestrator itself has run mechanical tests/`gate` (`exit 0`) and verified `git diff --name-only` against `Write Scope` (skip only for trivial 5–10 line copy/config tweaks with no logic).
     - Worker job: fresh-context read-only audit of `git diff`, callers, and all **4 Anti-Imitation Locks** below.
- **Direction B — Main chat is ALREADY on `Gemini 4 Carbon`:**
  - Build plans and perform final acceptance directly in Main (`inherit`), and delegate ALL scouting to `invoke_subagent(..., Model="flash")`.
  - **Coding >15 lines or >1 file in Main or via `Model="inherit"` is FORBIDDEN.** You **MUST** offload bounded Sky Task Contracts to `neon-implementer` (`model="gemini-4-neon-medium"`) via `swarm`, verify `git diff --name-only` + `C1..Cn` yourself, perform final anti-imitation review in Main, and `kill` the worker immediately once its work is landed.

---

## Step-by-Step `swarm` Lifecycle

### Flow A: `carbon-architect` / `carbon-reviewer` (when Main is `Neon` / `Hydrogen`)

1. **Spawn read-only Carbon worker:** call `swarm`:
   - `action`: `"add"`
   - `name`: `"carbon-architect"` (for planning) or `"carbon-reviewer"` (for final review)
   - `model`: `"gemini-4-carbon-high"`
   - `workspace`: `"inherit"` (read-only!)
   - `brief`: compact 20–40 line assignment ending with:
     `Do NOT edit, create, or delete any files. Post your structured findings on the board mentioning @coordinator when done.`
   - Optionally call `swarm(action="title", title="...")` if the board has no title yet. Output the returned `open_board` line verbatim on its own line and **end your turn** — the system wakes you automatically when `@coordinator` is mentioned.

2. **Mandatory Checklist for `carbon-reviewer` (include in `brief`):**
   - The agreed plan and exact `Write Scope` (allowed modified files).
   - All **4 Anti-Imitation Locks**:
     - **Locked yardstick:** confirm existing tests, gate scripts (`gate`, `verify`), and project rules were neither modified nor weakened (`git diff --name-only`).
     - **No bypass scripts:** confirm no ad-hoc script, stub, or hand-crafted output JSON/HTML was written to bypass a required project pipeline, builder, or skill.
     - **Physical provenance:** whenever an external pipeline or gate was required, verify fresh artifacts exist on disk (`run_id` folders, logs, receipts) with matching output `sha256` digests and timestamps.
     - **Sound logic:** verify no `skip`, empty `assert`, hardcoded test answers, or silent `except: pass` blocks were introduced.
   - Board output format: severity-ranked blockers (`file:line`, failure scenario, fix) + final verdict (`pass` or `fix_required`) addressed to `@coordinator`.

3. **Read Board & Kill Immediately:**
   - Read the worker's post via `read_board`.
   - **Immediately terminate** via `swarm(action="kill", name="carbon-architect")` (or `"carbon-reviewer"`).

---

### Flow B: `neon-implementer` (when Main is `Carbon` and edit is >15 lines or >1 file)

1. **Spawn Neon coder with a Sky Task Contract:** call `swarm`:
   - `action`: `"add"`
   - `name`: `"neon-implementer"` (or descriptive task name / `tasks` array for parallel non-overlapping slices)
   - `model`: `"gemini-4-neon-medium"`
   - `workspace`: `"inherit"` for a single sequential writer in the main working copy, OR `"share"` when spawning parallel writers on disjoint files so each gets its own working copy.
   - `brief`: compact 20–30 line **Sky Task Contract** (`Goal`, `Known Facts`, `Allowed Reads`, exact `Write Scope`, `Numbered Checks` `C1..Cn`, `Stop Rule` + safety rules: no `git commit`/`push`/`rm`, stop and mention `@coordinator` if blocked, post modified files + check results mentioning `@coordinator` when done).
   - End your turn to wait for `@coordinator` wakeup.

2. **Verify, Land & Kill Immediately:**
   - Read the worker's post via `read_board`.
   - If `workspace="share"` was used, inspect and land/merge its changes into the main working copy **before** calling `kill` (since `kill` deletes a `share` workspace).
   - Run `git diff --name-only` against `Write Scope` and execute `C1..Cn` yourself in Main, then run the 4 Anti-Imitation Locks review on the diff.
   - **Immediately terminate** via `swarm(action="kill", name="neon-implementer")` so finished workers never linger.
