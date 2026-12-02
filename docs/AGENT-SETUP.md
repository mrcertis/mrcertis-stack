# Agent Setup Runbook (`mrcertis-stack`)

🇬🇧 **English (Canonical Agent Prompt)** · [🇷🇺 **Русская версия**](AGENT-SETUP.ru.md)

Execute this runbook **only** when the user explicitly asks you to install or update `mrcertis-stack`. Goal: set up a clean, verified installation across the user's active hosts (**Codex**, **Claude Code**, **Antigravity**) while backing up and preserving all existing private settings, keys, and project registries.

---

## 1. Inspect the Environment (Read-Only First)

1. Detect OS (`macOS` / `Linux` / `WSL`) and check which AI coding hosts the user actually has installed:
   - **Codex** (`~/.codex`, `codex --version`)
   - **Claude Code** (`~/.claude`, `claude --version`)
   - **Antigravity** (`~/.gemini/antigravity-cli` or `~/.gemini/config`, `agy --version`)
2. Check prerequisites: `git`, `node` / `npm`, `python3` (3.11+ recommended), `uv`, `rg` (ripgrep), and `trash` (`trash` on macOS, `trash-cli` / `gio` on Linux).
3. Choose paths **outside iCloud / cloud-synced folders** (never use `~/Documents` or `~/Desktop` on macOS):
   - Tools checkout root: `~/tools` (clone this repo to `~/tools/mrcertis-stack` if not already there)
   - Optional LLM Wiki root: `~/Knowledge/LLM Wiki`
4. Never print API keys, auth tokens, or full `config.toml` / `.claude.json` contents in chat. Never scan or modify `~/.codex/PROJECTS.md`.
5. If an older installation (`codex-stack`, `gstack`, or tools inside `~/Documents`) is present, review [UPGRADE.md](UPGRADE.md) and ask before moving/trashing legacy directories.

---

## 2. Present a Short Plan & Confirm ("ok")

Before writing any files, show the user in plain language (in Russian if the user wrote in Russian, or English if in English):
- Which hosts were detected (`Codex`, `Claude Code`, `Antigravity`);
- Exact target directories (`~/tools`, `~/Knowledge/LLM Wiki`, host config folders);
- Which recommended companion tools from [plugins.en.md](../plugins.en.md) (`Ponytail`, `Z.A.E.B.A.L.`, `Context7`, `Emil`, `Graphify`, `RTK`, optional `GSD Core`) are missing and whether to install them now.

Proceed after the user's explicit **"ok"**.

---

## 3. Run the Multi-Host Installer (Dry-Run → Apply)

From `~/tools/mrcertis-stack`, run dry-run first, inspect the planned file list, then run with `--apply` passing flags for every installed host:

```bash
python3 scripts/install_config.py \
  --codex-home "$HOME/.codex" \
  --tools-root "$HOME/tools" \
  --wiki-root "$HOME/Knowledge/LLM Wiki" \
  --claude-home "$HOME/.claude" \
  --antigravity-home "$HOME/.gemini"
```

*(Omit `--claude-home` or `--antigravity-home` if the user does not use that host. When ready, re-run with `--apply`.)*

What `--apply` does automatically:
- Creates a `0700` timestamped private backup in `~/.codex/stack-backups/<timestamp>/` before touching any file;
- Installs the shared English `AGENTS.md` (substituting real `TOOLS_ROOT` and `WIKI_ROOT` paths and preserving any existing `MTGA` block), stack hook (`hooks/mrcertis-stack/stack-context.py`), `stack-start` skill, and the 4 thin Codex role agents (`planner`, `implementer`, `scout`, `reviewer` in `~/.codex/agents/`);
- For Claude Code: links `@~/.codex/AGENTS.md` in `~/.claude/CLAUDE.md` (or writes the full adapter if `CLAUDE.md` did not exist) and installs the 4 thin Claude role agents (`~/.claude/agents/{planner,implementer,scout,reviewer}.md` without `Skill`-catalog bloat);
- For Antigravity: installs `~/.gemini/config/plugins/mrcertis-stack/` (`plugin.json`, `hooks.json`, `hooks-adapter.py`, `sync-from-codex.py`, `scripts/agy-usage-report.py`, `rules/99-host-antigravity.md`, `skills/carbon-architect/SKILL.md`), auto-splits `AGENTS.md` into `<24 KB` rule files, and sets `"model": "Gemini 4 Neon (Medium)"` in `~/.gemini/antigravity-cli/settings.json` (preserving all existing keys and backing it up in `stack-backups`).

---

## 4. Install Approved Companion Skills & Plugins

For each companion tool approved by the user in Step 2, follow the official upstream commands in [plugins.en.md](../plugins.en.md) and [INSTALL.md](INSTALL.md):
1. **Ponytail (`v5.2.0+`):** install in Codex (`codex plugin marketplace add DietrichGebert/ponytail --ref v5.2.0 && codex plugin add ponytail@ponytail`) and Claude Code (`/plugin marketplace add DietrichGebert/ponytail` → `/plugin install ponytail@ponytail`). Remind the user to trust hooks in `/hooks`.
2. **Z.A.E.B.A.L.:** clone `https://github.com/howdeploy/Z.A.E.B.A.L.git` into `~/tools/Z.A.E.B.A.L`, install `~/.zaebal/core/` + `zaebal` skill, and wire the `UserPromptSubmit` hook ([ZAEBAL.md](ZAEBAL.md)).
3. **Context7 MCP:** merge from [mcp.example.toml](../global-config/mcp.example.toml) without duplicating existing entries; let the user complete OAuth (`codex mcp login context7`) or set their env key themselves.
4. **UI & Code Navigation (as requested):** `emil-design-eng` (`npx skills@latest add emilkowalski/skills`), `graphifyy` (`uv tool install graphifyy`), `rtk`, optional `refero-design`, optional `gsd-core` (`npx @opengsd/gsd-core@latest --codex --global`).
5. **MTGA:** leave **off** unless the user explicitly asks to enable it. Do **not** install `gstack`, `Pencil`, or `Agentation`.

---

## 5. Verify & Report Honestly

1. Run smoke checks:
   - Confirm no `<WIKI_ROOT>` or `<TOOLS_ROOT>` placeholders remain in `~/.codex/AGENTS.md`;
   - Run `printf '%s' '{"hook_event_name":"SessionStart"}' | python3 ~/.codex/hooks/mrcertis-stack/stack-context.py`;
   - If Antigravity is installed, run `python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py --selftest` and verify rule chunks in `rules/` are `<24 KB`.
2. Report clearly to the user:
   - Backup directory path;
   - Exact hosts and components installed + verified;
   - Remaining 1-time human actions (trusting hooks in `/hooks`, Context7 OAuth login, opening a fresh session) from [AFTER-INSTALL.md](AFTER-INSTALL.md).
