# Changelog — `mrcertis-stack`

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
