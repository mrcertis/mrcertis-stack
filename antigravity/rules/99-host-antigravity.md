---
trigger: always_on
---

# Antigravity Host Adapter (`mrcertis-stack`)

Shared Core rules from `~/.codex/AGENTS.md` are synced into this plugin as `01-agents.md` .. `0N-agents.md` (<=24 KB per file). Shared on-demand rules live under `~/.codex/rules/` (`delegation.md`, `workflows.md`, `wiki-and-gsd-reference.md`; `host-codex.md` is Codex-only) and are read only when triggered by `~/.codex/AGENTS.md`. Apply these Antigravity tool mappings, model ladder rules, and Sky 5.0.5 MCP conventions at all times:

| In Codex / Claude / GSD rules | In Antigravity |
| --- | --- |
| skill `$name` or `/name` | read `SKILL.md` from available skills (`~/.agents/skills/`, `~/.codex/skills/`, plugin `skills/`) |
| `AskUserQuestion` / `request_user_input` | `ask_question` (for structured choices) or plain text (for yes/no questions) |
| subagent `Task(...)` / `spawn_agent` / `Agent` | `invoke_subagent` (use `Workspace: "share"` for isolated parallel writers) |
| `apply_patch` / `Edit` / `Write` | `edit_file` / `write_file` |
| `Read` / `Grep` / `Glob` | `read_file` and `run_command` (`rg`, `fd`) |
| `Bash` / `shell` | `run_command` (sandboxed by default; `BypassSandbox: true` only when a command actually hits sandbox restrictions) |
| `multi_tool_use.parallel` | multiple tool calls in a single response (or `run_workflow` for multi-agent fan-out) |
| `web.run` / `WebSearch` | `exa` (`web_search_exa`, `web_search_advanced_exa`, `web_fetch_exa` — semantic/open web search) + `tavily` (`tavily_search`, `tavily_extract`, `tavily_map` — targeted domain/date search and extraction; do not duplicate identical queries across both), `crawl4ai` (`crawl_pages`) for full-page reading, built-in `search_web` as lightweight fallback |
| `~/.codex/hooks.json` / `~/.claude/settings.json` | `~/.gemini/config/plugins/mrcertis-stack/hooks.json` |
| Optional GSD runtime | `node "$HOME/.codex/gsd-core/bin/gsd-tools.cjs" ...` and workflows in `$HOME/.codex/gsd-core/workflows/` |
| Project registry | `~/.codex/PROJECTS.md` (read-only, only on explicit request) |

## Re-syncing `~/.codex/AGENTS.md`

Whenever `~/.codex/AGENTS.md` is updated, re-sync the Antigravity rule chunks with:

```bash
python3 ~/.gemini/config/plugins/mrcertis-stack/sync-from-codex.py
```

## Thin Orchestrator, Two-Way Model Ladder & 4x Quota Guard

- **Default CLI model:** `Gemini 4 Neon (Medium)` (`gemini-4-neon-medium`, configured in `~/.gemini/antigravity-cli/settings.json`).
- **4x Gemini quota guard:** Never pass `--agent` in `agy` CLI, never create custom subagents (`define_subagent`), and never add agents inside plugins — custom agents drain Gemini quota 4x faster. Use only built-in subagents (`self`, `research`, `image-generator`) and native `swarm` via the `carbon-architect` skill.
- **Strict `Model` alias rules in `invoke_subagent` and `run_workflow`:**
  - `Model="flash_lite"` — pure mechanical tasks only (JSON schema validation, formatting, literal grep).
  - `Model="flash"` (`Gemini 4 Hydrogen` / `Gemini Helium`) — **mandatory in ALL modes** (whether Main runs `Neon`, `Carbon`, `Helium`, or `Hydrogen`) for broad codebase/docs scouting (`research`, >3–4 files or unknown locations), fact gathering, triage, and simple isolated helpers. **No Trivial Delegation:** answer directly in Main when answerable from context or 1–3 targeted reads/commands on known files. On "find all" / inventory searches, if output is paginated or truncated, the scout must page to the end or explicitly report `INCOMPLETE`. Never run broad scouting in Main or via `Model="inherit"`.
  - `Model="inherit"` — active main chat model (recommended default: `Gemini 4 Neon (Medium)` for standard orchestration and `run_workflow`). **In Mode B (`Gemini 4 Neon (XHigh)` or `Gemini 4 Carbon`), calling `invoke_subagent(..., Model="inherit")` is strictly forbidden** so the heavy planner never leaks into child subagents (route scouting to `Model="flash"` and coding to `swarm` `helium-implementer` or MCP `sky`).
  - **`Model="pro"` is strictly forbidden** as a cost-saving tier or on routine tasks, because remapping `"pro"` to a flagship model would cause severe quota drain.
- **Mandatory Two-Way `swarm` Ladder via `carbon-architect`** (`~/.gemini/config/plugins/mrcertis-stack/skills/carbon-architect/SKILL.md`):
  - **Mode A — Main is `Gemini 4 Neon (Medium/Low)`, `Helium`, or `Hydrogen`:** for any non-trivial feature, refactor, or bugfix, read `carbon-architect` and spawn a read-only `gemini-4-neon-xhigh` (`Gemini 4 Neon (XHigh)`) worker via `swarm` (calling `kill` immediately after reading its response; use `gemini-4-carbon-high` **only on explicit request** for critical architecture) at two gates:
    1. **Pre-code (`neon-architect`):** architecture, decomposition into Sky Task Contracts, and plan flaw review. Pass a compact file list or `flash` scout digest in the brief (target ~10–15 turns; do not use the planner for wide repo search).
    2. **Post-gate acceptance (`neon-reviewer`):** strictly **after** the orchestrator runs mechanical tests/`gate` (`exit 0`) and verifies `git diff --name-only` against `Write Scope`. Fresh-context read-only audit of `git diff`, callers, and all **4 Anti-Imitation Locks** (locked tests/gates, no bypass scripts, physical `run_id`/`sha256` provenance on disk, zero `skip`/`except: pass`/stubs). **Allowed skips:** (a) trivial 5–10 line copy/config edits with no logic; (b) `r2` re-review after targeted fixes directly verifiable by tests/`git diff` in Main; (c) 2nd+ identical pipeline runs on an already-reviewed scaffold. Pass exact `git diff`/file list and receipt paths (target ~10–15 turns).
  - **Mode B — Main is `Gemini 4 Neon (XHigh)` or `Gemini 4 Carbon`:** plan and perform final acceptance directly in Main, keep all scouting on `Model="flash"`, **never call `invoke_subagent(..., Model="inherit")`**, and **never write >15 lines or edit >1 file directly in Main**. Read `carbon-architect` and offload bounded Sky Task Contracts to `helium-implementer` (`model="gemini-helium-xhigh"`) via `swarm` (calling `kill` immediately after landing and verifying) or via optional MCP `sky` (`gemini-helium-xhigh`).

## Sky Task Contracts, Sky 5.0.5 MCP Selection & Verification Semantics

- Pass each worker a compact 20–30 line contract (`Goal`, `Known Facts`, `Allowed Reads`, exact `Write Scope`, `Numbered Checks` `C1..Cn`, `Stop Rule`). Do not weaken tests/gates or bypass failing required tools. Set `Workspace: "share"` / `workspace: "share"` for parallel writers on disjoint files.
- **Sky 5.0.5 MCP selection (optional, native `agy --print`, no GPT Sky):** Antigravity uses two optional Sky MCP servers invoked through native `agy --print` (no `--agent`, so the 4x quota multiplier does not apply; `useG1Credits: false`):
  - `sky` (`gemini-helium-xhigh`, `~/.sky-agy-hydrogen-5.0.5`) — primary bounded coder for Sky contracts: features, bugfixes, refactors, tests, and parallel edits (`$1.50 / $7.50` per 1M input/output tokens; optional `reasoning_effort: "high"` or `"medium"` for simpler contracts).
  - `sky_neon` (`gemini-4-neon-high`, `~/.sky-agy-neon-5.0.5`) — complex analysis, architectural investigation, and tasks requiring Neon (optional `reasoning_effort: "xhigh"`).
  - Do **not** use GPT-based Sky servers (`sky_sol`, `gpt-6-luna`, `gpt-6.2-sol`) in Antigravity.
- **Preflight & `C1..Cn` semantics:** before spawning a worker, verify check executables exist in the active runtime (`command -v` / venv path) without running full test suites twice. At least one `C1..Cn` must check requested behavior or value (never bare "file exists / exit 0"). Verify multi-step numeric outputs with deterministic scripts or SQL rather than mental math.
- **Completion status & truncation semantics:** worker replies start on line 1 with `DONE`, `BLOCKED`, or `NEEDS_CONTEXT`. Recover in-turn from technical stale-read/format errors inside `Write Scope`. Lost exit codes or raw capture overflows without a saved disk log fail a check; intentional `gate`/`rtk` `<= 2 KB` stdout tails with the full log saved on disk are valid.

## Time, Token & USD Cost Report (On-Demand Only)

- **Disabled by default.** Do **not** run or include cost reports in routine sessions unless project rules or the user explicitly request them.
- When requested, run (substituting `<conversation-id>` from `<user_information>`, or the project's own script path if specified):

  ```bash
  python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py <conversation-id>
  ```

- Include all three output tables verbatim:
  1. **Model Family Summary** (per 1M tokens input / output / cached: `Gemini Helium` `$1.50 / $7.50 / $0.075`, `Gemini 4 Hydrogen` `$1.50 / $7.50 / $0.075`, `Gemini 4 Neon` `$3.00 / $15.00 / $0.15`, `Gemini 4 Carbon` `$4.00 / $20.00 / $0.20`) with USD totals and shares.
  2. **Stage Split** (Main / Subagents / Swarm / Workflow, when child agents ran).
  3. **Per-Agent Breakdown** (duration, turns, input/output/cached tokens and USD totals).
- Never fabricate token counts, durations, or costs manually.
