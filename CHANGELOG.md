# Changelog — `mrcertis-stack`

## v2.1 (2.1.1) — 2026-12-19 (Modular Rules, Neon/Helium XHigh, `gpt-6.3-astra`, Sky 5.0.5 & Ponytail 5.4.0)

- **Modular global rules:** shrunk `global-config/AGENTS.md` to shared Core rules and moved on-demand sections into `global-config/rules/{delegation.md,host-codex.md,workflows.md,wiki-and-gsd-reference.md}`. Updated `scripts/install_config.py` to render `<TOOLS_ROOT>` and `~/.codex` across all rule files (plus fresh `CLAUDE.md`) with dry-run, backup+manifest, idempotency, and non-directory/symlink pre-checks.
- **Antigravity two-way swarm (`Neon XHigh <-> Helium XHigh`):** updated `antigravity/rules/99-host-antigravity.md`, `skills/carbon-architect/SKILL.md`, and `antigravity/scripts/agy-usage-report.py` (`Gemini Helium` at `$1.50/$7.50/$0.075` per 1M tokens). Kept `gemini-4-carbon-high` explicit-only, banned Mode B `Model="inherit"`, and made cost reports on-demand only.
- **Codex & Claude role updates:** promoted `planner` and `reviewer` Codex agents to `gpt-6.3-astra` (`high`); aligned all 4 Codex and Claude agents on `DONE|BLOCKED|NEEDS_CONTEXT`, `INCOMPLETE` pagination reporting, preflight/semantic `C1..Cn` checks, and `<=2 KB` log tails with full disk logs.
- **Optional Sky 5.0.5 MCP templates:** added sanitized `sky`/`sky_neon` JSON examples (`global-config/mcp.antigravity.example.json`) and commented `sky`/`sky_sol` TOML examples (`global-config/mcp.example.toml`) with zero bundled binaries. Documented the note in `plugins.json` without changing auto-install targets.
- **Ponytail `5.4.0`:** bumped `ponytail` pin in `plugins.json` from `v5.2.0` to `v5.4.0`.
- **Formal README rewrite:** rewrote `README.md` and `README.en.md` in a concise engineering style with explicit attribution to `https://github.com/howdeploy/kisa-stack`.
- **Validator hardening:** registered all 4 `global-config/rules/*.md` files in `scripts/validate.py` and added private-leak and legacy plugin-name checks.

## 2.1.0 — 2026-12-02 (Turnkey Installer, Lean Catalog, Per-Model Cost Rule & Branch Cleanup)

- **Turnkey `./install.sh` + `plugins.json` + `scripts/install_plugins.py`:** one-command dry-run/apply setup for configs, thin role agents, hooks, bundled skills, and the approved core toolset across Codex, Claude Code, and Antigravity.
- **Bundled universal `skills/researcher/SKILL.md`:** clean Exa + Tavily + Crawl4AI research skill with step-by-step env/MCP setup docs (`mcp.example.toml`, `mcp.claude.example.json`, `mcp.antigravity.example.json`).
- **Core stack additions:** added `Craft Anything` (`v0.6.1` with SHA256 + codesign verification), `REA` (`rea-agents@6.5.0`, Node 22.19+ preflight), `Choirboy Prompt` (on-demand clone without auto-hooks), `Crawl4AI`, `Exa/Tavily MCP`, and targeted `Matt Pocock` (`grill-with-docs` + `domain-modeling` only).
- **Optional / recommended tier:** `GSD Core` (for large multi-phase projects), `Refero`, and `SL UI Library`.
- **Per-model token & USD cost rule in `global-config/AGENTS.md`:** promoted mandatory per-model token/cost breakdown to shared Core `Handoff` rules across all three hosts (verbatim `agy-usage-report.py` tables in Antigravity; telemetry-based per-model reporting in Codex/Claude Code).
- **Lean `stack-start` & catalog cleanup:** `prepare_project.py` now scaffolds a clean repo skeleton (`AGENTS.md`, `CURRENT-WORK.md`, `./gate`, `.gitignore`); removed excluded tools (`Impeccable`, `Emil`, `code-review`, `Deploychan`, `ObsidianDataWeave`, `last30days`, `MTGA`, `Agentation`, `TypeSafe AI`) and enforced this via `scripts/validate.py`.
- **GitHub hygiene:** closed superseded PR #1 and deleted obsolete `claude/*` branches (SHAs backed up externally).

## 2.0.0 — 2026-12-02 (Renamed to `mrcertis-stack`: 3-Host Thin Orchestrator, Sky Contracts & Anti-Imitation Locks)

- **Renamed repository:** `codex-stack` → **`mrcertis-stack`**, supporting **Codex**, **Claude Code**, and **Antigravity (Gemini 4)** from one unified installer (`scripts/install_config.py --codex-home --claude-home --antigravity-home`).
- **Token-lean English LLM instructions + Bilingual (`RU + EN`) human guides:** `global-config/AGENTS.md`, `global-config/CLAUDE.md`, subagent prompts, and skills are now written in compact English (35–45% lower per-turn token tax), while keeping `(Core)` Russian/user-language ELI5 replies in chat. Added `README.en.md`, `plugins.en.md`, `docs/EXPLAINER.md`, `docs/EXPLAINER.en.md`, and `docs/AGENT-SETUP.ru.md`.
- **Thin Orchestrator & Sky Task Contracts (no GSD required):** phased workflow (*clarify → flagship architecture/plan → Sky 20–30 line task contracts → independent gate & flagship review*) now works out of the box in every repository without requiring `.planning/` GSD (GSD remains optional).
- **Cross-host Model Ladder & Thin Role Subagents:**
  - Bundled 4 thin Claude Code subagents (`planner` on `claude-fable-5-2` `high`, `implementer` on `claude-opus-5-5` without `Skill`-catalog bloat, `scout` on `claude-sonnet-5-5`, `reviewer` on `claude-opus-5-5` `high`) and 4 thin Codex TOML subagents (`gpt-6.2-astra` `high`, `gpt-6.2-sol`, `gpt-reserve`).
  - Bundled Antigravity plugin (`antigravity/`) with `<24 KB` rule splitter, default CLI model `Gemini 4 Neon (Medium)` written to `antigravity-cli/settings.json` (preserving existing keys), `agy-usage-report.py` token/USD cost calculator (including `swarm` workers via `members.json` and transcript fallback), mandatory `Model="flash"` (`Hydrogen`) scouting in all modes (`Model="pro"` banned for cost-saving), and mandatory two-way `swarm` (+ `kill`) delegation in `carbon-architect` (`Neon` → `gemini-4-carbon-high` for plan/review; `Carbon` → `neon-implementer` on `gemini-4-neon-medium` for coding >15 lines or >1 file).
- **4 Anti-Imitation Locks:** locked test/gate files outside `Write Scope`, strict ban on ad-hoc bypass scripts when pipelines fail, independent `git diff --name-only` + physical `run_id`/`sha256` receipt checks, and adversarial flagship diff review.
- **Cleanup:** `Pencil` and `Agentation` removed from recommended stack; `MTGA` set to optional (off by default).

## 1.1.0 — 2026-10-14

- Removed `gstack`; moved `Tools` and `LLM Wiki` out of iCloud (`~/tools`, `~/Knowledge`); added Ponytail 5.2.0 and Refero + Impeccable + Emil design workflow.
