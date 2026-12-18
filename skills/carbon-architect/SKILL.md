---
name: carbon-architect
description: Mandatory Antigravity two-way swarm delegation between Gemini 4 Neon (XHigh) for architecture/review and Gemini Helium (XHigh) for bounded coding. Read and invoke whenever (1) the main chat runs on Neon Medium/Low, Helium, or Hydrogen and enters architecture/planning or final anti-imitation acceptance (spawn gemini-4-neon-xhigh), OR (2) the main chat runs on Neon XHigh or Carbon and needs any code edit >15 lines or >1 file (spawn helium-implementer on gemini-helium-xhigh for bounded Sky Task Contracts).
---

# Two-Way Swarm Model Ladder (`neon-architect` / `neon-reviewer` / `helium-implementer`)

This skill explicitly instructs the agent to invoke Antigravity's native `swarm` tool to enforce the model ladder deterministically — without manual UI model switching and without `define_subagent` (which drains Gemini quota 4x faster).

> **Why this skill exists:** In standard `invoke_subagent`, the `Model="pro"` tier alias does not guarantee a specific model and is strictly forbidden as an economy tier (routine scouting and helpers must always use `Model="flash"` in all modes). Native `swarm` accepts exact model IDs (`gemini-4-neon-xhigh`, `gemini-helium-xhigh`, `gemini-helium-high`; `gemini-4-carbon-high` only on explicit request for critical architecture).

---

## Mandatory Two-Way Invocation Rules

- **Scouting (ALL modes) & No Trivial Delegation:** Answer directly in Main when answerable from context or 1–3 targeted reads/commands on known files. Delegate broad codebase/docs scouting (>3–4 files or unknown locations) to `invoke_subagent(..., Model="flash")`. On "find all" / inventory searches, if output is paginated or truncated, the scout must page to the end or explicitly report `INCOMPLETE`.
- **Mode A — Main chat runs on `Gemini 4 Neon (Medium/Low)`, `Helium`, or `Hydrogen`:**
  1. **Pre-code Architecture & Plan Gate (`neon-architect`, mandatory):**
     - Before coding any non-trivial feature, refactor, migration, parser, or complex bugfix.
     - Worker role: inspect relevant code slices (strictly read-only), decompose the work into Sky Task Contracts (`Goal`, `Known Facts`, `Allowed Reads`, exact `Write Scope`, `Numbered Checks` `C1..Cn`, `Stop Rule`), and check for race conditions, missed callers, and edge cases. Pass a compact file list or `flash` scout digest in the brief (target ~10–15 turns; never use the planner for wide repo exploration).
  2. **Post-gate Acceptance & Anti-Imitation Review (`neon-reviewer`, mandatory):**
     - Run **strictly after** the orchestrator itself has run mechanical tests/`gate` (`exit 0`) and verified `git diff --name-only` against `Write Scope`.
     - **Allowed skips:** (a) trivial 5–10 line copy/config tweaks with no logic; (b) `r2` re-review after targeted fixes directly verifiable by tests/`git diff` in Main; (c) 2nd+ identical pipeline runs on an already-reviewed scaffold.
     - Worker role: fresh-context read-only audit of `git diff`, callers, and all **4 Anti-Imitation Locks** below. Pass exact `git diff`/file list and receipt paths in the brief (target ~10–15 turns).
- **Mode B — Main chat runs on `Gemini 4 Neon (XHigh)` or `Gemini 4 Carbon`:**
  - Build plans and perform final acceptance directly in Main, and route all scouting to `invoke_subagent(..., Model="flash")`.
  - **Calling `invoke_subagent(..., Model="inherit")` (which leaks the heavy planner into child subagents) and coding >15 lines or >1 file in Main are strictly forbidden.** Offload bounded Sky Task Contracts to `helium-implementer` (`model="gemini-helium-xhigh"`) via `swarm` or via optional MCP `sky` (`gemini-helium-xhigh`), verify `git diff --name-only` and `C1..Cn` yourself, perform final anti-imitation review in Main, and `kill` finished swarm workers immediately after landing their work.

---

## Sky 5.0.5 MCP Selection (Optional, Antigravity)

When external Sky 5.0.5 MCP servers are configured (native `agy --print`, no `--agent`, `useG1Credits: false`; templates in `global-config/mcp.antigravity.example.json`):

- `sky` (`gemini-helium-xhigh`, `~/.sky-agy-hydrogen-5.0.5`) — primary bounded coder for Sky Task Contracts: features, bugfixes, refactors, tests, and parallel edits (`$1.50 / $7.50` per 1M input/output tokens; optional `reasoning_effort: "high"` or `"medium"` for simpler tasks).
- `sky_neon` (`gemini-4-neon-high`, `~/.sky-agy-neon-5.0.5`) — complex analysis, architectural investigation, and tasks requiring Neon (optional `reasoning_effort: "xhigh"`).
- Do **not** configure or call GPT-based Sky servers (`sky_sol`, `gpt-6-luna`, `gpt-6.2-sol`) in Antigravity.

---

## Step-by-Step `swarm` Lifecycle

### Flow A: `neon-architect` / `neon-reviewer` (Mode A: Main is `Neon Medium/Low` / `Helium` / `Hydrogen`)

1. **Spawn read-only planner/reviewer worker:** call `swarm`:
   - `action`: `"add"`
   - `name`: `"neon-architect"` (for planning) or `"neon-reviewer"` (for final review)
   - `model`: `"gemini-4-neon-xhigh"` (use `"gemini-4-carbon-high"` only on explicit request for critical architecture)
   - `workspace`: `"inherit"` (read-only)
   - `brief`: compact 20–40 line assignment ending with:
     `Do NOT edit, create, or delete any files. Post your structured findings on the board mentioning @coordinator when done.`
   - Optionally call `swarm(action="title", title="...")` if the board has no title yet. End your turn to wait for `@coordinator` wakeup.

2. **Mandatory Checklist for `neon-reviewer` (include in `brief`):**
   - The agreed plan and exact `Write Scope` (allowed modified files).
   - All **4 Anti-Imitation Locks**:
     - **Locked yardstick:** confirm existing tests, gate scripts (`gate`, `verify`), and project rules were neither modified nor weakened (`git diff --name-only`).
     - **No bypass scripts:** confirm no ad-hoc script, stub, or hand-crafted output JSON/HTML was written to bypass a required project pipeline, builder, or skill.
     - **Physical provenance:** whenever an external pipeline or gate was required, verify fresh artifacts exist on disk (`run_id` folders, logs, receipts) with matching output `sha256` digests and timestamps.
     - **Sound logic:** verify no `skip`, empty `assert`, hardcoded test answers, or silent `except: pass` blocks were introduced.
   - Board output format: severity-ranked blockers (`file:line`, failure scenario, fix) + final verdict (`pass` or `fix_required`) addressed to `@coordinator`.

3. **Read Board & Kill Immediately:**
   - Read the worker's post via `read_board`.
   - Immediately terminate via `swarm(action="kill", name="neon-architect")` (or `"neon-reviewer"`).

---

### Flow B: `helium-implementer` (Mode B: Main is `Neon XHigh` / `Carbon` and edit is >15 lines or >1 file)

1. **Preflight & Spawn Helium XHigh coder with a Sky Task Contract:**
   - Before spawning, verify check executables exist in the active runtime (`command -v` / venv path) without running full test suites twice.
   - Ensure at least one `C1..Cn` verifies requested behavior or value (never bare "file exists / exit 0"), and multi-step numeric outputs use deterministic calculation, script, or SQL rather than mental math.
   - Call `swarm`:
     - `action`: `"add"`
     - `name`: `"helium-implementer"` (or descriptive task name / `tasks` array for parallel non-overlapping slices)
     - `model`: `"gemini-helium-xhigh"`
     - `workspace`: `"inherit"` for a single sequential writer in the main working copy, or `"share"` for parallel writers on disjoint files.
     - `brief`: compact 20–30 line **Sky Task Contract** (`Goal`, `Known Facts`, `Allowed Reads`, exact `Write Scope`, `Numbered Checks` `C1..Cn`, `Stop Rule` — reply starts on line 1 with `DONE`, `BLOCKED`, or `NEEDS_CONTEXT` mentioning `@coordinator`, recover in-turn from technical stale-read/format errors inside `Write Scope`, stop only if genuinely ambiguous, blocked, or needing files outside `Write Scope`; safety rules: no `git commit`/`push`/`rm`).
   - End your turn to wait for `@coordinator` wakeup.

2. **Verify, Land & Kill Immediately:**
   - Read the worker's post via `read_board`.
   - If `workspace="share"` was used, inspect and land/merge its changes into the main working copy **before** calling `kill` (since `kill` deletes a `share` workspace).
   - Run `git diff --name-only` against `Write Scope` and execute `C1..Cn` yourself in Main. Lost exit code or raw capture overflow without a saved disk log fails a check; intentional `gate`/`rtk` `<= 2 KB` stdout tails with the full log saved on disk are valid. Run the 4 Anti-Imitation Locks review on the diff.
   - Immediately terminate via `swarm(action="kill", name="helium-implementer")`.

---

## Cost Report (`agy-usage-report.py`)

Cost reporting is **on-demand only** (disabled by default unless project rules or the user explicitly request it). When requested, run:

```bash
python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py <conversation-id>
```

and include all output tables verbatim.
