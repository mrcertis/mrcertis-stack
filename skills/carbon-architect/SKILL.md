---
name: carbon-architect
description: Official Antigravity swarm delegation to Gemini 4 Carbon (High) for system architecture, phase/plan decomposition, plan flaw hunting, and final adversarial anti-imitation review (plus optional offloading of bounded Sky contract coding to Gemini 4 Neon when the main chat runs on Carbon). Read and invoke whenever the main chat runs on Neon or Hydrogen and enters planning or final non-trivial acceptance.
---

# Carbon Architect & Anti-Imitation Reviewer (`swarm`)

This skill explicitly instructs the agent to invoke Antigravity's native `swarm` tool to run **`gemini-4-carbon-high`** at critical architectural and verification gates — without manual UI model switching and without `define_subagent` (which drains 4x Gemini quota).

> **Why this skill exists:** In standard `invoke_subagent`, the `Model="pro"` tier alias does not guarantee `Carbon` today and is strictly forbidden as an economy tier (routine scouting/helpers must use `Model="flash"` so future remapping of `"pro"` to Carbon never causes a quota spike). Native `swarm` accepts exact model IDs (`gemini-4-carbon-high`, `gemini-4-neon-medium`, `gemini-4-hydrogen-high`).

---

## When to Invoke

1. **Architecture & Plan Gate (`carbon-architect`) when main chat is NOT on Carbon (e.g., on `Neon`):**
   - Before coding any medium/large feature, refactor, migration, parser, or complex bugfix.
   - Worker job: inspect relevant code slices (strictly read-only), decompose the work into Sky Task Contracts (`Goal`, `Known Facts`, `Allowed Reads`, `Write Scope`, `Numbered Checks` `C1..Cn`), and hunt for race conditions, missed callers, and edge cases.

2. **Final Acceptance & Anti-Imitation Gate (`carbon-reviewer`) when implementation ran on `Neon` / `Hydrogen`:**
   - Run **strictly after** the orchestrator itself has run mechanical tests/`gate` (`exit 0`) and verified `git diff --name-only` against `Write Scope` (skip only for trivial 5–10 line copy/config tweaks with no logic).
   - Worker job: fresh-context read-only audit of `git diff`, callers, and all **4 Anti-Imitation Locks** below.

3. **Reverse Scenario (main chat is ALREADY on `Carbon`):**
   - Build plans and perform final reviews directly in the main chat (`inherit`), delegate scouting to `invoke_subagent(..., Model="flash")`, and optionally offload multi-file Sky contract coding to `neon-implementer` (`model="gemini-4-neon-medium"`, `workspace="share"`) via `swarm`.

---

## Step-by-Step `swarm` Lifecycle

### Step 1. Spawn the targeted read-only worker
Call `swarm`:
- `action`: `"add"`
- `name`: `"carbon-architect"` (for planning) or `"carbon-reviewer"` (for final review)
- `model`: `"gemini-4-carbon-high"`
- `workspace`: `"inherit"` (read-only!)
- `brief`: compact 20–40 line assignment ending with:
  `Do NOT edit, create, or delete any files. Post your structured findings on the board mentioning @coordinator when done.`

If the board has no title yet, optionally call `swarm(action="title", title="...")`. Output the returned `open_board` line verbatim on its own line in your reply to the user and **end your turn** — the system wakes you automatically when `@coordinator` is mentioned.

### Step 2. Mandatory Checklist for `carbon-reviewer` (include in `brief`)
Always pass in the `brief`:
1. The agreed plan and exact `Write Scope` (allowed modified files).
2. All **4 Anti-Imitation Locks**:
   - **Locked yardstick:** confirm existing tests, gate scripts (`gate`, `verify`), and project rules were neither modified nor weakened (`git diff --name-only`).
   - **No bypass scripts:** confirm no ad-hoc script, stub, or hand-crafted output JSON/HTML was written to bypass a required project pipeline, builder, or skill.
   - **Physical provenance:** whenever an external pipeline or gate was required, verify fresh artifacts exist on disk (`run_id` folders, logs, receipts) with matching output `sha256` digests and timestamps.
   - **Sound logic:** verify no `skip`, empty `assert`, hardcoded test answers, or silent `except: pass` blocks were introduced.
3. Board output format: severity-ranked blockers (`file:line`, failure scenario, fix) + final verdict (`pass` or `fix_required`) addressed to `@coordinator`.

### Step 3. Read Board & Kill Worker Immediately
When awakened by the board notification:
1. Read the worker's post via `read_board`.
2. **Immediately terminate the worker** via `swarm(action="kill", name="carbon-architect")` (or `"carbon-reviewer"`) so finished workers never linger. *(For a writing `neon-implementer` using `workspace="share"`, merge/cherry-pick its commit first before calling `kill`, since `kill` deletes its `share` workspace).*
