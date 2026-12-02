---
name: stack-start
description: Bootstrap a brand-new project from a plain-language idea (e.g., "let's build a site", "давай сделаем сайт/бота/приложение"). Scaffolds a lean repo skeleton (AGENTS.md, CURRENT-WORK.md <= 250 lines, fast ./gate script) and optionally hands over to GSD (gsd-new-project) for large multi-phase projects.
---

# Start a New Project Cleanly (`stack-start`)

The user describes the desired product in plain words; they do not need to memorize skill names or CLI flags.

1. Identify the target project directory from the user's request. Never initialize inside `$HOME`, `~/Documents` / `~/Desktop` (cloud-synced folders), or the `mrcertis-stack` repository itself.
2. Run `scripts/prepare_project.py --project /abs/path/to/project` to idempotently scaffold the lean repository skeleton (`AGENTS.md`, `CURRENT-WORK.md`, executable `gate`, and basic `.gitignore`) without overwriting existing files.
3. Follow the core phased workflow from `~/.codex/AGENTS.md`:
   - Clarify product requirements in short focused rounds (use `grill-with-docs` for deeper discovery; ask whether the user wants lightweight phased execution or optional `.planning/` GSD via `gsd-new-project` for large projects).
   - Run architecture & plan decomposition on the host's flagship model (**Carbon** / **Fable 5.2 `high`** / **GPT-6.2-Astra `high`**).
   - Wire real project tests/linters into `./gate` so every check exits `0/1` with `<= 2 KB` tail.
4. For UI projects, check optional **Refero** (`refero-design`) for visual references when connected, or **SL UI Library** when real component source is requested.
