# MrCertis Stack (`mrcertis-stack`)

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

[Русский](README.md) · **English**

Modular global instructions, thin role-based subagents, verification rules, and a curated skill catalog for **Codex**, **Claude Code**, and **Antigravity (Gemini 4)**.

Repository structure and modular rule organization are inspired by [howdeploy/kisa-stack](https://github.com/howdeploy/kisa-stack).

---

## Components (v2.1)

1. **Modular global rules (`global-config/`):**
   - [`global-config/AGENTS.md`](global-config/AGENTS.md) — compact shared Core rules loaded by all hosts.
   - `global-config/rules/` — on-demand rule modules:
     - [`delegation.md`](global-config/rules/delegation.md) — thin orchestration, Sky Task Contracts, preflight `C1..Cn` checks, 4 Anti-Imitation Locks, and allowed repeat-review skips.
     - [`host-codex.md`](global-config/rules/host-codex.md) — Codex model ladder, remote server hygiene, and optional `sky_sol` delegation workflow.
     - [`workflows.md`](global-config/rules/workflows.md) — on-demand routing for Ponytail 5.4.0, Z.A.E.B.A.L., Graphify, Choirboy Prompt, Refero, SL UI Library, REA, Craft Anything, Context7, and Exa/Tavily/Crawl4AI.
     - [`wiki-and-gsd-reference.md`](global-config/rules/wiki-and-gsd-reference.md) — reference rules for Graphify and optional GSD (`.planning/`).
   - [`global-config/CLAUDE.md`](global-config/CLAUDE.md) — Claude Code adapter using `@~/.codex/AGENTS.md` as its sole `@`-include.
2. **Thin orchestration & Sky Task Contracts:**
   - The main session handles dialogue, planning, and acceptance; known targets requiring 1–3 reads stay in Main, while broad discovery is delegated to read-only scouts (required to page to completion or return `INCOMPLETE`).
   - Independent tasks are dispatched to fresh workers via compact 20–30 line contracts (`Goal`, `Known Facts`, `Allowed Reads`, exact `Write Scope`, `Numbered Checks` `C1..Cn`, `Stop Rule`).
   - Worker responses start on line 1 with `DONE`, `BLOCKED`, or `NEEDS_CONTEXT`; multi-step checks write full logs to disk and emit a `<= 2 KB` error tail with the exit code.
3. **4 Anti-Imitation Locks:**
   - Existing tests, gate scripts, and project rules remain outside worker `Write Scope`.
   - Required tool or pipeline failures halt work immediately without bypass scripts or stubs.
   - The orchestrator independently verifies `git diff --name-only`, `C1..Cn` exit codes, and physical disk provenance (`run_id` / `sha256`).
   - Non-trivial diffs undergo fresh read-only flagship review after gates pass (`r2` re-reviews verifiable by tests/diff in Main and 2nd+ identical pipeline runs on an already-reviewed scaffold may be skipped).
4. **Optional Sky 5.0.5 MCP templates (no bundled binaries):**
   - [`global-config/mcp.antigravity.example.json`](global-config/mcp.antigravity.example.json) — `sky` (`gemini-helium-xhigh`) and `sky_neon` (`gemini-4-neon-high`) templates via native `agy --print` (no `--agent`, no GPT backends).
   - [`global-config/mcp.example.toml`](global-config/mcp.example.toml) — commented `[mcp_servers.sky]` and `[mcp_servers.sky_sol]` templates for Codex.
   - Sky binaries are not included in this repository and must be installed separately.

---

## Cross-Host Model Ladder

| Host | Planning & final review | Bounded contract execution | Scouting & triage |
| --- | --- | --- | --- |
| **Antigravity** | `Gemini 4 Neon (XHigh)` (`gemini-4-neon-xhigh`, `neon-architect` / `neon-reviewer`; `gemini-4-carbon-high` only on explicit request) | `Gemini Helium (XHigh)` (`gemini-helium-xhigh`, `helium-implementer` via `swarm` or MCP `sky`) | `Model="flash"` (`Hydrogen` / `Helium`); `Model="pro"` and Mode B `Model="inherit"` are forbidden |
| **Codex** | `gpt-6.3-astra` (`high`, `planner` / `reviewer`; `medium` in Main) | `gpt-6.2-sol` (`high`, `implementer` / optional `sky_sol`; `low` for bounded server diagnosis) | `gpt-reserve` (`medium`, `scout`) |
| **Claude Code** | `Fable 5.2` (`claude-fable-5-2`, `high`, `planner`); review on `Opus 5.5` (`claude-opus-5-5`, `high`, `reviewer`) | `Opus 5.5` (`claude-opus-5-5`, `medium`, `implementer` in an isolated worktree) | `Sonnet 5.5` (`claude-sonnet-5-5`, `medium`, `scout`) |

In Antigravity, the default CLI model is `Gemini 4 Neon (Medium)` (`gemini-4-neon-medium`). Two-way swarm delegation is implemented via [`skills/carbon-architect/SKILL.md`](skills/carbon-architect/SKILL.md) and [`antigravity/rules/99-host-antigravity.md`](antigravity/rules/99-host-antigravity.md). Usage reporting via [`antigravity/scripts/agy-usage-report.py`](antigravity/scripts/agy-usage-report.py) is on-demand only (disabled by default unless project rules or the user request it).

---

## Quick Start

Prerequisites: `git`, `node` (`22.19+` / `24.11+` / `26+`), `python3` (`3.11+` recommended), `uv`, and at least one supported host (**Codex**, **Claude Code**, or **Antigravity**).

```bash
git clone https://github.com/mrcertis/mrcertis-stack.git ~/tools/mrcertis-stack
cd ~/tools/mrcertis-stack
./install.sh          # dry-run preview
./install.sh --apply  # install configs, rules, agents, hooks, and core plugins
```

To include optional integrations (`GSD Core`, `Refero`, `SL UI Library`):

```bash
./install.sh --apply --with-optional
```

For agent-assisted installation, see [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md) ([RU](docs/AGENT-SETUP.ru.md)).

> **Instruction language:** LLM-facing files (`global-config/*.md`, `global-config/rules/*.md`, agent definitions, and `SKILL.md` files) are written in compact English to reduce token usage and improve rule adherence. Chat replies default to Russian in plain language (ELI5) unless the user writes in another language or requests otherwise.

---

## Core & Optional Tooling

Full version pins and upstream links are maintained in [plugins.json](plugins.json) and [plugins.en.md](plugins.en.md) ([RU](plugins.md)):

- **Core:** Ponytail `5.4.0`, Z.A.E.B.A.L., RTK, Graphify, Context7 MCP, Choirboy Prompt (on-demand only), Crawl4AI, Exa + Tavily MCP, REA, Craft Anything, Matt Pocock (`grill-with-docs`, `domain-modeling`).
- **Optional:** GSD Core, Refero, SL UI Library.
- **Bundled skills:** [`stack-start`](skills/stack-start/SKILL.md), [`carbon-architect`](skills/carbon-architect/SKILL.md), [`researcher`](skills/researcher/SKILL.md).

---

## Repository Layout

| Path | Purpose |
| --- | --- |
| [`install.sh`](install.sh), [`plugins.json`](plugins.json) | Turnkey installer and core/optional catalog manifest (dry-run by default) |
| [`global-config/AGENTS.md`](global-config/AGENTS.md), `global-config/rules/` | Shared Core instructions and 4 modular rule files (`delegation`, `host-codex`, `workflows`, `wiki-and-gsd-reference`) |
| [`global-config/CLAUDE.md`](global-config/CLAUDE.md), `global-config/claude-agents/` | Claude Code host adapter and 4 thin role subagents |
| `global-config/codex-agents/` | 4 Codex TOML role agents (`planner`, `implementer`, `scout`, `reviewer`) |
| [`global-config/mcp.antigravity.example.json`](global-config/mcp.antigravity.example.json), [`global-config/mcp.example.toml`](global-config/mcp.example.toml) | MCP templates including optional Sky 5.0.5 entries (no binaries or secrets) |
| `antigravity/`, [`skills/carbon-architect/SKILL.md`](skills/carbon-architect/SKILL.md) | Antigravity plugin (`<=24 KB` rule splitter, hooks adapter, two-way `swarm` ladder, on-demand cost reporter) |
| [`scripts/install_config.py`](scripts/install_config.py), [`scripts/install_plugins.py`](scripts/install_plugins.py), [`scripts/validate.py`](scripts/validate.py) | Config installer with `0700` backups, plugin installer, and public distribution validator |

---

## Documentation

- Installation: [docs/INSTALL.md](docs/INSTALL.md) · [docs/AFTER-INSTALL.md](docs/AFTER-INSTALL.md) · [docs/UPGRADE.md](docs/UPGRADE.md)
- Agent setup: [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md) · [docs/AGENT-SETUP.ru.md](docs/AGENT-SETUP.ru.md)
- Operations & verification: [docs/USAGE.md](docs/USAGE.md) · [docs/VERIFY.md](docs/VERIFY.md) · [docs/HOOKS.md](docs/HOOKS.md) · [docs/SECURITY-CHECK.md](docs/SECURITY-CHECK.md)
- Architecture overview: [docs/EXPLAINER.en.md](docs/EXPLAINER.en.md) · [docs/EXPLAINER.md](docs/EXPLAINER.md)
- Changelog: [CHANGELOG.md](CHANGELOG.md)

Licensed under [MITNC-1.0](LICENSE) (`LicenseRef-MITNC-1.0`). Third-party attributions and upstream licenses are listed in [NOTICE.md](NOTICE.md).
