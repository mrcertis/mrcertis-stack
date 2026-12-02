# Working on This Repository (`mrcertis-stack`)

This is the public distribution of **MrCertis Stack** (`mrcertis-stack`) for **Codex**, **Claude Code**, and **Antigravity**. Opening this repository does NOT authorize installing it on the local machine; only install when explicitly requested by the user (follow `docs/AGENT-SETUP.md`).

- **Agent instructions inside `.md` / `.toml` templates (`global-config/`, `skills/`, `antigravity/rules/`) MUST be written in concise English** (lower token overhead and higher instruction-following accuracy across models), while human-facing guides and READMEs are maintained in **both Russian and English**.
- `global-config/AGENTS.md` is the distributable global template; this root `AGENTS.md` governs work on this repository itself.
- Never commit real `PROJECTS.md`, `config.toml`, API keys, tokens, personal home paths (`/Users/<username>/`), private project names, session logs, personal Wiki notes, or backups.
- Do not vendor full source copies of third-party skills/plugins: link to upstream repositories and official installers in `plugins.md` / `plugins.en.md`, preserving authorship (`NOTICE.md`).
- After any edit, run:
  1. `python3 scripts/validate.py`
  2. `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`
  3. `git diff --check`
- Keep `EXPECTED` in `scripts/validate.py`, `README.md` / `README.en.md`, `plugins.md` / `plugins.en.md`, and `scripts/install_config.py` synchronized.
