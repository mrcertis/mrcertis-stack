@~/.codex/AGENTS.md

# Claude Code Host Adapter (MrCertis Stack)

The `@~/.codex/AGENTS.md` import above loads the shared Core rules for all hosts. Everything marked **(Core)** applies identically in Claude Code. Below are the Claude Code tool mappings, model ladder, and thin subagent roles.

## Tool Mappings

| In shared rules | In Claude Code |
|---|---|
| skill `$name` | `/name` or the `Skill` tool |
| subagent / `spawn_agent` | `Agent` tool (`~/.claude/agents/*.md`) |
| `apply_patch` | `Edit` / `Write` (always `Read` before editing) |
| `multi_tool_use.parallel` | multiple tool calls in a single assistant response |
| `web.run` | `WebSearch` / `WebFetch` (plus `exa` / `tavily` MCP if connected) |
| MCP `server.tool` | `mcp__server__tool` |
| branches `codex/...` | branches `claude/...` |
| `~/.codex/hooks.json` | `~/.claude/settings.json` (`hooks`, `permissions`) |
| Wiki compile `--backend codex` | `--backend claude` |

## Model Ladder & Effort

| Role | Model | Effort |
|---|---|---|
| Architecture, phase decomposition & plan flaw review (`planner`, `gsd-planner`, `gsd-plan-checker`) | **Fable 5.2** (`claude-fable-5-2`) | **high** |
| Main session (Thin Orchestrator: user dialogue, Sky contract dispatch, acceptance) | Opus 5.5 (or Sonnet 5.5 on routine work) | medium; high on hard trade-offs |
| Bounded Sky contract executor (`implementer`, `gsd-executor`) | Opus 5.5 (or Sonnet 5.5 on simple contracts) | medium |
| Read-only codebase/docs/log scout (`scout`, `gsd-codebase-mapper`) | Sonnet 5.5 (`claude-sonnet-5-5`) | medium |
| Fresh-context diff & anti-imitation reviewer (`reviewer`, `gsd-code-reviewer`) | Opus 5.5 (`claude-opus-5-5`) | high |

When the main session runs on Opus or Sonnet, spawn the `planner` subagent (`claude-fable-5-2`, `high`) for architecture and plan review so planning always uses the flagship model without manual `/model` switching. Haiku is disabled by default (it skips searches and verification checks).

## Thin Subagents & Worktrees

Custom thin agents live in `~/.claude/agents/` (intentionally omitting the `Skill` tool so subagents do not pay a ~30 KB skill-catalog tax on every turn):
- `planner` (`claude-fable-5-2`, `high`, read-only) — architecture, Sky task contracts, and pre-execution plan flaw hunting;
- `scout` (`claude-sonnet-5-5`, read-only) — fast search returning exact `file:line` paths and a ≤15-line digest;
- `implementer` (`claude-opus-5-5`, `isolation: worktree`) — bounded Sky contract writer (1 independent plan task = 1 fresh worker);
- `reviewer` (`claude-opus-5-5`, `high`, read-only) — verifies `git diff --name-only` against `Write Scope` and audits all 4 Anti-Imitation Locks.

Prefer `scout` over built-in `Explore` (which ignores `CLAUDE.md`). Keep `.claude/worktrees/` in `.gitignore`.
