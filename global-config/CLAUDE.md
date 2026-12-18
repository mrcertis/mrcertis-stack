@~/.codex/AGENTS.md

# Claude Code Host Adapter (MrCertis Stack)

The `@~/.codex/AGENTS.md` import above is the sole `@`-include and loads the shared Core rules for all hosts. Everything marked **(Core)** applies identically in Claude Code. Shared on-demand rules live under `~/.codex/rules/` (`delegation.md`, `workflows.md`, and `wiki-and-gsd-reference.md`; `host-codex.md` is Codex-only) and are read only when triggered by `~/.codex/AGENTS.md`. Below are the Claude Code tool mappings, model ladder, and thin subagent roles.

## Tool Mappings

| In shared rules | In Claude Code |
| --- | --- |
| skill `$name` | `/name` or the `Skill` tool |
| subagent / `spawn_agent` | `Agent` tool (`~/.claude/agents/*.md`) |
| `apply_patch` | `Edit` / `Write` (always `Read` before editing) |
| `multi_tool_use.parallel` | multiple tool calls in a single assistant response |
| `web.run` | `WebSearch` / `WebFetch` (plus `exa` / `tavily` MCP if connected) |
| MCP `server.tool` | `mcp__server__tool` |
| branches `codex/...` | branches `claude/...` |
| `~/.codex/hooks.json` | `~/.claude/settings.json` (`hooks`, `permissions`) |

## Model Ladder & Effort

| Role | Model | Effort |
| --- | --- | --- |
| Architecture, phase decomposition & plan flaw review (`planner`, `gsd-planner`, `gsd-plan-checker`) | **Fable 5.2** (`claude-fable-5-2`) | **high** |
| Main session (Thin Orchestrator: user dialogue, Sky contract dispatch, acceptance) | Opus 5.5 (or Sonnet 5.5 on routine work) | medium; high on hard trade-offs |
| Bounded Sky contract executor (`implementer`, `gsd-executor`) | Opus 5.5 (or Sonnet 5.5 on simple contracts) | medium |
| Read-only codebase/docs/log scout (`scout`, `gsd-codebase-mapper`) | Sonnet 5.5 (`claude-sonnet-5-5`) | medium |
| Fresh-context diff & anti-imitation reviewer (`reviewer`, `gsd-code-reviewer`) | Opus 5.5 (`claude-opus-5-5`) | high |

When the main session runs on Opus or Sonnet, spawn the `planner` subagent (`claude-fable-5-2`, `high`) for architecture and plan review so planning always uses the flagship model without manual `/model` switching. Haiku is disabled by default (it skips searches and verification checks).

## Thin Subagents & Worktrees

Custom thin agents live in `~/.claude/agents/` (intentionally omitting the `Skill` tool so subagents do not pay a ~30 KB skill-catalog tax on every turn). Every agent starts its reply on line 1 with `DONE`, `BLOCKED`, or `NEEDS_CONTEXT`:
- `planner` (`claude-fable-5-2`, `high`, read-only) — architecture, Sky Task Contracts with preflight and semantic `C1..Cn` checks, and pre-execution plan flaw hunting;
- `scout` (`claude-sonnet-5-5`, read-only) — fast search returning exact `file:line` paths, a ≤15–20 line digest, and exhaustive pagination (or explicit `INCOMPLETE`);
- `implementer` (`claude-opus-5-5`, `isolation: worktree`) — bounded Sky contract writer (1 independent plan task = 1 fresh worker), validating `C1..Cn` with full disk logs and ≤2 KB error tails;
- `reviewer` (`claude-opus-5-5`, `high`, read-only) — verifies `git diff --name-only` against `Write Scope`, audits all 4 Anti-Imitation Locks, and verifies check semantics and disk provenance.

Prefer `scout` over built-in `Explore` (which ignores `CLAUDE.md`). Keep `.claude/worktrees/` in `.gitignore`.
