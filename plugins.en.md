# Plugins, Skills & MCP Catalog (`mrcertis-stack`)

[🇷🇺 **Русский**](plugins.md) · 🇬🇧 **English**

Complete map of the stack's verified tools. The machine-readable manifest lives in [plugins.json](plugins.json) and installs in one command via [`./install.sh --apply`](install.sh) (`./install.sh` for dry-run, `--with-optional` for optional extras, `--only id1,id2` for selective installs). We never vendor third-party binaries or commit API keys.

---

## 1. Bundled Inside `mrcertis-stack` (Installed Automatically)

| Component | Path in repo | Purpose |
|---|---|---|
| **Global Core + Role Agents** | [global-config/](global-config/) | Shared `AGENTS.md`, `CLAUDE.md` adapter, 4 thin agents (`planner`, `implementer`, `scout`, `reviewer`), and MCP templates for all 3 hosts |
| **Antigravity Plugin + Cost Reporter** | [antigravity/](antigravity/) | `<24 KB` rule chunker, `Gemini 4 Neon (Medium)` CLI default, hook bridge, and token/`$` reporter including `swarm` workers (`agy-usage-report.py`) |
| **`carbon-architect`** | [skills/carbon-architect/SKILL.md](skills/carbon-architect/SKILL.md) | Mandatory two-way `swarm` ladder (`Neon` → `Carbon High` for plan/review; `Carbon` → `neon-implementer` for coding >15 lines / >1 file) |
| **`stack-start`** | [skills/stack-start/SKILL.md](skills/stack-start/SKILL.md) | New-project bootstrapper: scaffolds a lean repo skeleton (`AGENTS.md`, `CURRENT-WORK.md <= 250`, `./gate`, `.gitignore`) |
| **`researcher`** | [skills/researcher/SKILL.md](skills/researcher/SKILL.md) | Source-verified web research (`quick-scan` / `deep-research`) using `Exa` + `Tavily` + `Crawl4AI` |

---

## 2. Core Turnkey Stack (Installed via `./install.sh --apply`)

| Tool & Repo | Type | Purpose | Installation / Notes |
|---|---|---|---|
| **[Ponytail](https://github.com/DietrichGebert/ponytail)** | Plugin + hooks | Lazy senior dev mode: minimal complete change after reading existing code, never cutting validation or security | Installed by `./install.sh --apply` (Codex `v5.2.0`; Claude `/plugin install ponytail@ponytail`; trust hooks in `/hooks`) |
| **[Z.A.E.B.A.L.](https://github.com/howdeploy/Z.A.E.B.A.L)** | Skill + hook | Mandatory honest self-audit when criticism is addressed to the agent | Cloned to `~/tools/Z.A.E.B.A.L`, copied to `~/.zaebal/core` and host skill dirs ([details](docs/ZAEBAL.md)) |
| **[RTK](https://github.com/rtk-ai/rtk)** | CLI | Compresses noisy `git`/`pytest`/`npm` output to save tokens; compatible with Sky (raw CLI stays available directly) | `brew install rtk` (macOS) + `rtk init -g --codex` / `--agent claude --auto-patch --no-trust-filters` |
| **[Graphify (`graphifyy`)](https://github.com/Graphify-Labs/graphify)** | CLI + skill | Project knowledge graph (`query`, `path`, `explain`, `update`) on explicit request | `uv tool install graphifyy` + `graphify install --platform codex\|claude\|antigravity` |
| **[Context7](https://github.com/upstash/context7)** | MCP | Up-to-date library and SDK docs matched to exact versions | `https://mcp.context7.com/mcp` (OAuth via `codex mcp login context7` or `CONTEXT7_API_KEY`) |
| **[Choirboy Prompt](https://github.com/howdeploy/choirboy-prompt)** | Dossier repo | Loads established team decisions **strictly on demand** | Cloned to `~/tools/choirboy-prompt` **without** running its `install.sh` (no auto-hooks) |
| **[Crawl4AI](https://github.com/unclecode/crawl4ai)** | CLI (`crwl`) | Fast JS-capable web crawler returning clean Markdown / JSON | `uv tool install --python ">=3.11" crawl4ai` (Chromium: optional `crawl4ai-setup`) |
| **[Exa](https://github.com/exa-labs/exa-mcp-server) + Tavily MCP** | MCP | Primary web/code search pair for the bundled `researcher` skill | MCP entries merged automatically; export `EXA_API_KEY` and `TAVILY_API_KEY` ([guide](docs/INSTALL.md#exa-и-tavily-mcp-для-researcher)) |
| **REA (`rea-agents@6.5.0`)** | MCP | Reverse engineering for shipped binaries, packages, and Electron/JS apps when source is unavailable | `npx -y rea-agents@6.5.0 mcp` (requires **Node >= 22.19.0** / 24.11+ / 26+) |
| **[Craft Anything](https://github.com/storytold/craft-anything)** | CLI + MCP (Rust) | Evidence-backed clean-room inspection & rebuild engine with automated diff checks | Release `v0.6.1` installed to `~/.local/bin/craft-anything-cli` with `SHA256` + `codesign` check + MCP `craft-anything-cli mcp` |
| **[Matt Pocock Skills](https://github.com/mattpocock/skills)** | 2 skills | Deep code-grounded requirements grilling (`grill-with-docs`) and domain modeling (`domain-modeling`) | Installs **only these 2 skills** (`--skill grill-with-docs --skill domain-modeling`) |

---

## 3. Optional / Recommended Extras (`./install.sh --apply --with-optional`)

| Tool & Repo | Purpose | Installation / Link |
|---|---|---|
| **[GSD Core](https://github.com/open-gsd/gsd-core)** | Heavy phase-management workflow (`.planning/`) — **recommended for large, long-running projects** | `npx @opengsd/gsd-core@latest --codex --global` (and `--claude --global`) |
| **[Refero](https://github.com/referodesign/refero_skill)** · [MCP](https://refero.design/mcp) | Recommended optional UI/product reference search via MCP + `refero-design` skill (live search requires paid plan) | `codex plugin marketplace add referodesign/refero_skill && codex plugin add refero@refero` |
| **[SL UI Library](https://github.com/SLtowl/sl-ui-library)** | Recommended source-backed UI component library (HTML/CSS/JS/React/Next.js; Node 22+) | Integrate per-project via the upstream repo docs |
