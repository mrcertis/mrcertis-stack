---
name: stack-start
description: Bootstrap a brand-new project from a plain-language idea (e.g., "let's build a site", "давай сделаем сайт/бота/приложение"). Installs Impeccable locally, sets up a lean repo skeleton (AGENTS.md, CURRENT-WORK.md <= 250 lines, fast check/gate), and optionally hands over to GSD (gsd-new-project) if the user wants full GSD tracking.
---

# Start a New Project Cleanly (`stack-start`)

The user describes the desired product in plain words; they do not need to memorize skill names or CLI flags.

1. Identify the target project directory from the user's request. Never initialize inside `$HOME`, `~/Documents` / `~/Desktop` (cloud-synced folders), or the `mrcertis-stack` repository itself.
2. Run `scripts/prepare_project.py --project /abs/path/to/project` (pass `--host claude` in Claude Code or `--host antigravity` in Antigravity). It installs `impeccable` locally into `.agents/skills/impeccable` (or `.claude/skills/impeccable`) while preserving existing skills. If offline or npm fails, report the exact error honestly without faking installation.
3. Follow the core phased workflow from `~/.codex/AGENTS.md`:
   - Clarify product requirements in short focused rounds (ask whether the user wants lightweight phased execution or full `.planning/` GSD via `gsd-new-project`).
   - Run architecture & plan decomposition on the host's flagship model (**Carbon** / **Fable 5.2 `high`** / **GPT-6.2-Astra `high`**).
   - Initialize the lean repository skeleton: `AGENTS.md` (active project rules only, no dated changelog), `CURRENT-WORK.md` (capped at 250 lines), and a single fast `gate` / `check` command (`exit 0/1`, ≤2 KB error tail).
4. For UI projects, check Refero (`refero-design`) for visual references when connected, build structure with local `impeccable`, and refine motion with `emil-design-eng`.
