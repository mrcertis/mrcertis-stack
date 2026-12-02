# Agent Setup Runbook (`mrcertis-stack`)

🇬🇧 **English (Canonical Agent Prompt)** · [🇷🇺 **Русская версия**](AGENT-SETUP.ru.md)

Execute this runbook **only** when the user explicitly asks you to install or update `mrcertis-stack`. Goal: set up a clean, turnkey, verified installation across the user's active hosts (**Codex**, **Claude Code**, **Antigravity**) while backing up and preserving all existing private settings, keys, and project registries.

---

## 1. Inspect the Environment (Read-Only First)

1. Detect OS (`macOS` / `Linux` / `WSL`) and check which AI coding hosts are installed:
   - **Codex** (`~/.codex`, `codex --version`)
   - **Claude Code** (`~/.claude`, `claude --version`)
   - **Antigravity** (`~/.gemini/antigravity-cli` or `~/.gemini/config`, `agy --version`)
2. Check prerequisites: `git`, `node` (**>= 22.19.0** for `REA`), `python3` (3.9+, 3.11+ recommended), `uv`, `rg` (ripgrep), and `trash`.
3. Keep tools **outside iCloud / cloud-synced folders** (never `~/Documents` or `~/Desktop` on macOS): default `~/tools/mrcertis-stack`.
4. Never print API keys, auth tokens, or full `config.toml` / `.claude.json` contents in chat. Never scan or modify `~/.codex/PROJECTS.md`.
5. If an older installation (`codex-stack`, `gstack`, or tools inside `~/Documents`) is present, review [UPGRADE.md](UPGRADE.md) and ask before moving legacy directories to Trash.

---

## 2. Present a Short Plan & Confirm ("ok")

Before writing any files, show the user in plain language:
- Detected hosts (`Codex`, `Claude Code`, `Antigravity`);
- What `./install.sh --apply` installs by default: shared configs, 4 thin role agents, hooks, bundled skills (`stack-start`, `carbon-architect`, `researcher`), and the core set in [plugins.json](../plugins.json) (`Ponytail`, `Z.A.E.B.A.L.`, `RTK`, `Graphify`, `Context7`, `Choirboy Prompt`, `Crawl4AI`, `Exa/Tavily MCP`, `REA`, `Craft Anything`, `grill-with-docs` + `domain-modeling`);
- Whether to include optional extras (`--with-optional`): `GSD Core` (for large projects), `Refero`, `SL UI Library`.

Proceed only after explicit **"ok"**.

---

## 3. Run the Turnkey Installer (Dry-Run → Apply)

From `~/tools/mrcertis-stack`, preview first, then apply:

```bash
./install.sh
./install.sh --apply
```

*(Add `--with-optional` for optional extras, or `--only id1,id2` / `--skip id1` for selective runs.)*

What `./install.sh --apply` does automatically:
- Saves `0700` private backups in `~/.codex/stack-backups/<timestamp>/`;
- Installs shared English `AGENTS.md`, `stack-context.py`, bundled skills (`stack-start`, `researcher`, `carbon-architect`), 4 thin Codex & Claude role agents, Antigravity plugin (`<24 KB` rule chunks, `agy-usage-report.py`), and `"model": "Gemini 4 Neon (Medium)"` in `~/.gemini/antigravity-cli/settings.json`;
- Installs core plugins, CLI tools, and MCP entries from [plugins.json](../plugins.json) (verifying `SHA256` + `codesign` for `craft-anything-cli`, cloning `Choirboy Prompt` on-demand without auto-hooks, and installing only `grill-with-docs` + `domain-modeling` from `mattpocock/skills`);
- Re-syncs canonical `AGENTS.md` and Antigravity rule chunks after `rtk init`.

---

## 4. Verify & Report Honestly

1. Confirm no `<TOOLS_ROOT>` placeholders remain in `~/.codex/AGENTS.md`.
2. Run smoke checks:
   - `printf '%s' '{"hook_event_name":"SessionStart"}' | python3 ~/.codex/hooks/mrcertis-stack/stack-context.py`
   - `craft-anything-cli --version`
   - `python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py --selftest` (if Antigravity is installed)
3. Report backup paths, verified components, and remaining human actions from [AFTER-INSTALL.md](AFTER-INSTALL.md) (trusting hooks in `/hooks`, exporting `EXA_API_KEY` / `TAVILY_API_KEY`, Context7 OAuth login).
