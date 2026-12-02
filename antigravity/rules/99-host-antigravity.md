---
trigger: always_on
---

# Antigravity Host Adapter (MrCertis Stack)

Shared Core rules from `~/.codex/AGENTS.md` are synced into this plugin as `01-agents.md` .. `0N-agents.md` (<24 KB per file). Apply these Antigravity tool mappings and model tiering rules at all times:

| In Codex / Claude / GSD rules | In Antigravity |
|---|---|
| skill `$name` or `/name` | read `SKILL.md` from available skills (`~/.agents/skills/`, `~/.codex/skills/`, plugin `skills/`) |
| `AskUserQuestion` / `request_user_input` | `ask_question` (for structured choices) or plain text (for simple yes/no) |
| subagent `Task(...)` / `spawn_agent` / `Agent` | `invoke_subagent` (use `Workspace: "share"` for isolated parallel writers) |
| `apply_patch` / `Edit` / `Write` | `edit_file` / `write_file` |
| `Read` / `Grep` / `Glob` | `read_file` and `run_command` (`rg`, `fd`) |
| `Bash` / `shell` | `run_command` |
| `multi_tool_use.parallel` | multiple tool calls in a single response (or `run_workflow` for multi-agent fan-out) |
| `web.run` / `WebSearch` | `search_web` |

## Re-syncing `~/.codex/AGENTS.md`

Whenever `~/.codex/AGENTS.md` is updated, re-sync the Antigravity rule chunks with:

```bash
python3 ~/.gemini/config/plugins/mrcertis-stack/sync-from-codex.py
```

## Thin Orchestrator, Mandatory Two-Way Model Ladder & 4x Quota Guard

- **Default CLI model:** `Gemini 4 Neon (Medium)` (`gemini-4-neon-medium`, set in `~/.gemini/antigravity-cli/settings.json`).
- **Never** create custom subagents (`define_subagent`) or pass `--agent` in `agy` CLI — custom agents drain Gemini quota 4x faster. Use only built-in subagents (`self`, `research`, `image-generator`) and native `swarm` via the `carbon-architect` skill.
- **Strict `Model` alias rules in `invoke_subagent` and `run_workflow`:**
  - `Model="flash_lite"` → pure mechanical tasks only (JSON schema validation, formatting, literal grep).
  - `Model="flash"` (`Gemini 4 Hydrogen`) → **MANDATORY in ALL modes** (whether Main is `Neon`, `Hydrogen`, or `Carbon`) for codebase/docs scouting (`research`), fact gathering, triage, and simple isolated helpers. Never use Main or `Model="inherit"` for broad scouting.
  - `Model="inherit"` → active main chat model (recommended default: **`Gemini 4 Neon (Medium)`** for everyday orchestration and bounded Sky contract coding).
  - **`Model="pro"` is STRICTLY FORBIDDEN as a cost-saving tier or on routine tasks:** once Antigravity maps `"pro"` to flagship `Carbon`, routine `"pro"` calls would cause severe subscription/cost drain.
- **Mandatory Two-Way `swarm` Ladder via `carbon-architect`:**
  - **When Main is `Gemini 4 Neon` (or `Hydrogen`):** for any non-trivial feature, refactor, or bugfix, you **MUST** read the `carbon-architect` skill and spawn a read-only `gemini-4-carbon-high` worker via `swarm` (terminating it via `kill` right after reading its response) at two mandatory gates:
    1. **Pre-code (`carbon-architect`):** system architecture, decomposition into Sky Task Contracts, and plan flaw hunting.
    2. **Post-gate acceptance (`carbon-reviewer`):** strictly **after** mechanical tests/`gate` exit `0` and `git diff --name-only` matches `Write Scope` — audits the diff and all **4 Anti-Imitation Locks** (unchanged tests/gates, zero ad-hoc bypass scripts, physical `run_id`/`sha256` provenance on disk, zero `skip`/`except: pass`/stubs).
  - **When Main is `Gemini 4 Carbon`:** plan and perform final acceptance directly in Main (`inherit`), keep ALL scouting on `Model="flash"` (`Hydrogen`), and **NEVER write >15 lines or edit >1 file directly in Main or via `Model="inherit"`** — you **MUST** read the `carbon-architect` skill and offload bounded Sky Task Contracts to `neon-implementer` (`model="gemini-4-neon-medium"`) via `swarm` (+ `kill` right after landing/verifying its work).

## Mandatory Post-Task Time, Token & USD Cost Report

At the end of any multi-step task, feature, review, or investigation, run:

```bash
python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py <conversation-id>
```

Include **all output tables** verbatim in your final reply (Model Family Summary at Hydrogen `$1.50/$7.50/$0.075`, Neon `$3.00/$15.00/$0.15`, Carbon `$4.00/$20.00/$0.20` per 1M tokens; Stage Split; Per-Agent Breakdown). Never fabricate token counts or costs manually.
